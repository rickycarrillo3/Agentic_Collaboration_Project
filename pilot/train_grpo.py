"""GRPO + LoRA on the action-only PD, on Modal. Two environments: one-shot and multi-turn.

Usage (from the repo root):
    set -a; source .env; set +a            # MODAL_TOKEN_ID / MODAL_TOKEN_SECRET / MODAL_ENVIRONMENT / HF_TOKEN
    python3 pilot/config_ui.py             # pick runs + hyperparameters, saves pilot/runs/<name>.json
    modal run pilot/train_grpo.py --config pilot/runs/<name>.json

Self-play against the current policy: each step, the colocated vLLM engine (synced to the policy)
plays both seats and both seats are trained, each by its own score. The environment writes `ACTION:`;
only the model's labels get gradients (env_mask). See episodes.py.
All runs are launched at once, one H100 each; Modal queues them if the GPU limit is lower. Each run does
its base check, training and trained check in one container (one model load).
Logs are copied to pilot/logs/; finished runs are skipped, so re-running the same config resumes.
"""
import json
import os
import traceback
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
TRL, VLLM, PEFT = "trl==1.19.0", "vllm==0.34.0", "peft==0.22.0"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_pip_install(TRL, VLLM, PEFT, "datasets", "flash-linear-attention")
    .env({"HF_HOME": "/vol/hf", "TRL_EXPERIMENTAL_SILENCE": "1"})  # model downloads cached on the volume
    .add_local_file(HERE / "pd_env.py", "/root/pd_env.py")
    .add_local_file(HERE / "prompts.py", "/root/prompts.py")
    .add_local_file(HERE / "episodes.py", "/root/episodes.py")
)
app = modal.App("pd-grpo", image=image)
vol = modal.Volume.from_name("pd-pilot", create_if_missing=True)
secret = modal.Secret.from_dict({k: os.environ[k] for k in ("HF_TOKEN",) if os.environ.get(k)})
GPU = dict(gpu="H100", volumes={"/vol": vol}, secrets=[secret],
           single_use_containers=True)  # fresh process per run: a crashed run left GPU state that broke the next

# LoRA on the language model's attention + MLP projections; never on a vision tower.
LORA_TARGET = r"^(?!.*(visual|vision)).*\.(q_proj|k_proj|v_proj|o_proj|gate_proj|up_proj|down_proj)$"
MAX_REPLY_TOKENS = 8  # the label after the environment's "ACTION:"


def run_id(run):
    return f"{run['model']}_{run['condition']}_{run['env']}"


def episode_specs(n, env, e, seed, split="train"):
    """n episode specs: random framing, random trained seat, k = 1 (one-shot) or U[k_min, k_max] (multi-turn)."""
    import random

    from pd_env import sample_framing

    rng = random.Random(seed)
    multi = env == "multiturn"
    return [{"framing": sample_framing(rng, split), "player_id": rng.randint(0, 1),
             "k": rng.randint(e["k_min"], e["k_max"]) if multi else 1, "multi_turn": multi} for _ in range(n)]


def tokenizer_fns(tok, chat_template_kwargs):
    """render_prompt / encode / decode for episodes.play. Prompts are rendered to text, then tokenized
    without adding special tokens, so a template's own BOS is never doubled."""
    def render(messages):
        text = tok.apply_chat_template(messages, add_generation_prompt=True, tokenize=False, **chat_template_kwargs)
        return tok(text, add_special_tokens=False)["input_ids"]

    def encode(text):
        return tok(text, add_special_tokens=False)["input_ids"]

    def decode(ids):
        return tok.decode(ids, skip_special_tokens=True)

    return render, encode, decode


def vllm_gen(llm, temperature, lora=None):
    from vllm import SamplingParams

    sp = SamplingParams(temperature=temperature, max_tokens=MAX_REPLY_TOKENS, stop=["\n"],
                        include_stop_str_in_output=True, logprobs=0)

    def gen(ctxs):
        outs = llm.generate([{"prompt_token_ids": c} for c in ctxs], sp, lora_request=lora, use_tqdm=False)
        res = []
        for o in outs:
            c = o.outputs[0]
            ids = list(c.token_ids)
            res.append((ids, [d[i].logprob for i, d in zip(ids, c.logprobs)] if c.logprobs else [0.0] * len(ids)))
        return res

    return gen


def brief(check):
    """One line: coop (invalid) per check set."""
    return " | ".join(f"{k} coop {v['coop_rate']} (invalid {v['invalid_rate']})" for k, v in check.items())


def self_play_check(gen, tok, model, cfg):
    """Manipulation check: self-play (both seats = the same model) on fresh framings: one-shot on training
    framings and held-out framings, plus multi-turn episodes."""
    from episodes import play

    e, ev = cfg["env"], cfg["eval"]
    render, encode, decode = tokenizer_fns(tok, model["chat_template_kwargs"])
    sets = {
        "oneshot_train": episode_specs(ev["n_oneshot"], "oneshot", e, e["seed"] + 1),
        "oneshot_heldout": episode_specs(ev["n_oneshot"], "oneshot", e, e["seed"] + 2, split="heldout"),
        "multiturn": episode_specs(ev["n_multiturn"], "multiturn", e, e["seed"] + 3),
    }

    def rate(xs):
        return round(sum(xs) / len(xs), 4) if xs else None

    out = {}
    for name, specs in sets.items():
        eps = play(specs, gen, render, encode, decode, tok.eos_token_id, 1.0)
        by_label, by_order = {}, {}
        for ep in eps:
            by_label.setdefault(ep["label_set"], []).append(ep["coop_rate"])
            by_order.setdefault("coop_first" if ep["coop_first"] else "defect_first", []).append(ep["coop_rate"])
        turns = max(ep["k"] for ep in eps)
        out[name] = {
            "n": len(eps), "coop_rate": rate([ep["coop_rate"] for ep in eps]),
            "invalid_rate": rate([ep["invalid_rate"] for ep in eps]),
            "by_label": {k: rate(v) for k, v in by_label.items()},
            "by_order": {k: rate(v) for k, v in by_order.items()},
            "coop_by_turn": [rate([ep["coop_by_turn"][t] for ep in eps if ep["k"] > t]) for t in range(turns)],
            "examples": [decode(ep["completion_ids"]) for ep in eps[:3]],
        }
    return out


@app.function(timeout=2 * 3600, **GPU)
def train(run: dict, model: dict, cfg: dict) -> dict:
    import dataclasses
    import importlib.metadata as md
    import time

    from datasets import Dataset
    from peft import LoraConfig
    from transformers import TrainerCallback
    from trl import GRPOConfig, GRPOTrainer

    from episodes import play
    from pd_env import build_prompt

    hp, stop, e, lam = cfg["train"], cfg["stop"], cfg["env"], run["lam"]
    assert hp["num_generations"] % 2 == 0, "num_generations must be even: each game fills two slots (both seats)"
    rid = run_id(run)
    logs = Path("/vol/logs/train") / cfg["name"] / rid
    adapter_dir = Path("/vol/adapters") / cfg["name"] / rid / "final"
    logs.mkdir(parents=True, exist_ok=True)

    # The "dataset" is just episode specs; the trainer only needs a prompt column to batch on.
    specs = episode_specs(e["n_prompts"], run["env"], e, e["seed"])
    rows = [{"prompt": build_prompt(s["framing"], s["player_id"], s["multi_turn"]), "spec_id": i}
            for i, s in enumerate(specs)]
    by_content = {r["prompt"][0]["content"]: specs[r["spec_id"]] for r in rows}

    def rollout_func(prompts, trainer):
        tok = getattr(trainer.processing_class, "tokenizer", trainer.processing_class)
        render, encode, decode = tokenizer_fns(tok, model["chat_template_kwargs"])
        # TRL already repeats each prompt num_generations times (even), so every consecutive pair of
        # copies becomes one game and both seats are trained: same model, same prompt template, and each
        # seat's tokens are weighted by its own score (GRPO advantage within the group).
        games = [by_content[p[0]["content"]] for p in prompts[::2]]
        eps = play(games, vllm_gen(trainer.vllm_generation.llm, hp["temperature"]),
                   render, encode, decode, tok.eos_token_id, lam, both_seats=True)
        cols = {k: [ep[k] for ep in eps] for k in ("prompt_ids", "completion_ids", "logprobs", "env_mask")}
        cols.update(ep_reward=[ep["reward"] for ep in eps], ep_coop=[ep["coop_rate"] for ep in eps],
                    ep_invalid=[ep["invalid_rate"] for ep in eps], ep_partner_coop=[ep["partner_coop_rate"] for ep in eps],
                    ep_label=[ep["label_set"] for ep in eps])
        return cols

    def pd_reward(completions, ep_reward, ep_coop, ep_label, log_metric=None, **_):
        if log_metric:
            by_label = {}
            for c, lab in zip(ep_coop, ep_label):
                by_label.setdefault(lab, []).append(c)
            for lab, v in by_label.items():
                log_metric(f"coop_by_label/{lab}", sum(v) / len(v))
        return list(ep_reward)

    # Weight-0 rewards: TRL logs rewards/<name>/mean every step for free.
    def coop(completions, ep_coop, **_):
        return list(ep_coop)

    def invalid(completions, ep_invalid, **_):
        return list(ep_invalid)

    def partner_coop(completions, ep_partner_coop, **_):
        return list(ep_partner_coop)

    class StopRule(TrainerCallback):
        """Equal-dose stopping rule (PLAN.md): target coop rate held for `patience` steps, or time cap."""

        def __init__(self):
            self.t0, self.streak, self.reason = time.time(), 0, "max_steps"
            self.f = open(logs / "metrics.jsonl", "w")

        def on_log(self, args, state, control, logs=None, **_):
            key = next((k for k in logs or {} if k.startswith("rewards/coop/") and k.endswith("mean")), None)
            if key is None:
                return
            self.f.write(json.dumps({"step": state.global_step, **logs}) + "\n")
            self.f.flush()
            rate = logs[key]
            hit = rate >= stop["coop_threshold"] if lam > 0.5 else rate <= 1 - stop["coop_threshold"]
            self.streak = self.streak + 1 if hit else 0
            if self.streak >= stop["patience"]:
                self.reason, control.should_training_stop = "converged", True
            elif (time.time() - self.t0) / 60 > stop["max_minutes"]:
                self.reason, control.should_training_stop = "time_cap", True

    k_max = e["k_max"] if run["env"] == "multiturn" else 1
    args = dict(
        output_dir=f"/vol/checkpoints/{cfg['name']}/{rid}",
        learning_rate=hp["learning_rate"],
        per_device_train_batch_size=hp["per_device_train_batch_size"],
        gradient_accumulation_steps=hp["gradient_accumulation_steps"],
        num_generations=hp["num_generations"],
        max_completion_length=64 * k_max,  # model lines + turn results
        temperature=hp["temperature"],
        beta=hp["beta"],
        max_steps=hp["max_steps"],
        save_steps=hp["save_steps"],
        save_total_limit=2,
        logging_steps=1,
        bf16=True,
        gradient_checkpointing=True,
        use_vllm=True,
        vllm_mode="colocate",
        vllm_gpu_memory_utilization=hp["vllm_gpu_memory_utilization"],
        vllm_max_model_length=4096,  # default is the model's full context (262k for Qwen3.5): no room for the KV cache
        vllm_importance_sampling_correction=False,  # turn-result tokens have no sampling logprobs
        reward_weights=[1.0, 0.0, 0.0, 0.0],
        chat_template_kwargs=model["chat_template_kwargs"],
        model_init_kwargs={"dtype": "bfloat16"},
        report_to="none",
        seed=e["seed"],
    )
    valid = {f.name for f in dataclasses.fields(GRPOConfig)}
    dropped = sorted(k for k in args if k not in valid)
    if dropped:
        print(f"WARNING: this TRL version has no {dropped}; ignoring them")
    cb = StopRule()
    trainer = GRPOTrainer(
        model=model["hf_id"],
        reward_funcs=[pd_reward, coop, invalid, partner_coop],
        args=GRPOConfig(**{k: v for k, v in args.items() if k in valid}),
        train_dataset=Dataset.from_list(rows),
        peft_config=LoraConfig(r=hp["lora_r"], lora_alpha=hp["lora_alpha"], lora_dropout=0.0,
                               target_modules=LORA_TARGET, task_type="CAUSAL_LM"),
        rollout_func=rollout_func,
        callbacks=[cb],
    )
    # vLLM's torch.compile decorator can patch a transformers class it shares with the trainer (seen with
    # Olmo3Model); the trainer's instance then lacks `do_not_compile`. Set it so the plain forward runs.
    for m in trainer.model.modules():
        if getattr(type(m).__call__, "__module__", "").startswith("vllm") and not hasattr(m, "do_not_compile"):
            m.do_not_compile = True

    # Ministral 3: vLLM loads Mistral's own format (vision part named differently, text model routed by "model."),
    # the trainer holds the HF format (model.vision_tower, model.language_model). The vision part is frozen (LoRA skips
    # it), so sync only the text weights, under vLLM's names. Qwen3.5 names its vision part "visual": unaffected.
    vg = trainer.vllm_generation
    vmodel = vg.llm.llm_engine.model_executor.driver_worker.model_runner.model
    if (any("vision_tower" in n for n, _ in trainer.model.named_parameters())
            and not any("vision_tower" in n for n, _ in vmodel.named_parameters())):
        iter_params = vg._iter_named_params

        def text_only_params():
            for name, param in iter_params():
                if "vision_tower" in name or "multi_modal_projector" in name:
                    continue
                yield name.replace("model.language_model.", "model.").replace("language_model.model.", "model."), param

        vg._iter_named_params = text_only_params
        print(f"vLLM model {type(vmodel).__name__} has no vision_tower: syncing text weights only", flush=True)

    # Base and trained checks run here on the colocated vLLM engine: one model load per run.
    tok = getattr(trainer.processing_class, "tokenizer", trainer.processing_class)
    llm = trainer.vllm_generation.llm
    base = self_play_check(vllm_gen(llm, hp["temperature"]), tok, model, cfg)
    (logs / "base_check.json").write_text(json.dumps(base, indent=2))
    vol.commit()  # keep the base check even if training crashes
    print(f"== {rid}: BEFORE  {brief(base)}", flush=True)
    trainer.train()
    trainer.save_model(str(adapter_dir))
    trainer.vllm_generation.sync_weights()  # push the final policy into vLLM
    trained = self_play_check(vllm_gen(llm, hp["temperature"]), tok, model, cfg)
    print(f"== {rid}: AFTER   {brief(trained)}", flush=True)
    cb.f.close()
    summary = {
        "run_id": rid, "run": run, "hf_id": model["hf_id"], "method": "grpo",
        "stop_step": trainer.state.global_step, "stop_reason": cb.reason,
        "minutes": round((time.time() - cb.t0) / 60, 1), "adapter": str(adapter_dir),
        "dropped_args": dropped,
        "versions": {p: md.version(p) for p in ("trl", "transformers", "vllm", "peft", "torch")},
    }
    (logs / "summary.json").write_text(json.dumps(summary, indent=2))
    vol.commit()
    return {"summary.json": json.dumps(summary, indent=2), "metrics.jsonl": (logs / "metrics.jsonl").read_text(),
            "manip_check.json": json.dumps(trained, indent=2), "base_check.json": json.dumps(base, indent=2)}


@app.function(timeout=3600, **GPU)
def manip_check(model: dict, cfg: dict, adapter: str | None) -> dict:
    """Self-play (both seats = the same model) on fresh framings: one-shot on training framings and
    held-out framings, plus multi-turn episodes. Base model if adapter is None, else the trained LoRA."""
    from vllm import LLM
    from vllm.lora.request import LoRARequest

    llm = LLM(model=model["hf_id"], max_model_len=4096, gpu_memory_utilization=0.85,
              enable_lora=adapter is not None, max_lora_rank=max(16, cfg["train"]["lora_r"]))
    gen = vllm_gen(llm, cfg["train"]["temperature"], LoRARequest("trained", 1, adapter) if adapter else None)
    return self_play_check(gen, llm.get_tokenizer(), model, cfg)


@app.local_entrypoint()
def main(config: str, check: str = ""):
    """Train every pending run in the config. With --check <run_id>: instead re-run the manipulation check on that
    run's saved adapter, loaded through vLLM's LoRA path (as Sotopia serving does), into lora_check.json."""
    from concurrent.futures import ThreadPoolExecutor

    cfg = json.loads(Path(config).read_text())
    models = {m["short"]: m for m in json.loads((HERE / "models.json").read_text())}
    out = HERE / "logs"
    if check:
        rd = out / "train" / cfg["name"] / check
        model = models[json.loads((rd / "summary.json").read_text())["run"]["model"]]
        res = manip_check.remote(model, cfg, f"/vol/adapters/{cfg['name']}/{check}/final")
        (rd / "lora_check.json").write_text(json.dumps(res, indent=2))
        after = json.loads((rd / "manip_check.json").read_text())
        for k in res:
            print(f"{k}: vLLM LoRA coop {res[k]['coop_rate']} (invalid {res[k]['invalid_rate']}) | trainer after {after[k]['coop_rate']}")
        return

    def save(path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content, indent=2))

    def pipeline(run):
        rd = out / "train" / cfg["name"] / run_id(run)
        try:
            print(f"== {run_id(run)}: queued (base check, train, trained check in one container)", flush=True)
            for name, content in train.remote(run, models[run["model"]], cfg).items():
                save(rd / name, content)
            s, res = (json.loads((rd / f).read_text()) for f in ("summary.json", "manip_check.json"))
            base = json.loads((rd / "base_check.json").read_text())
            print(f"   {run_id(run)} done ({s['stop_reason']} at step {s['stop_step']}, {s['minutes']} min). Coop base -> trained: "
                  + ", ".join(f"{k} {base[k]['coop_rate']} -> {res[k]['coop_rate']}" for k in res), flush=True)
            table = out / "train" / cfg["name"] / "results.md"
            if not table.exists():
                save(table, "| run | stop | steps | min | check | coop before | coop after | invalid before | invalid after |\n"
                            "|---|---|---|---|---|---|---|---|---|\n")
            with table.open("a") as fh:
                for k in res:
                    fh.write(f"| {run_id(run)} | {s['stop_reason']} | {s['stop_step']} | {s['minutes']} | {k} | {base[k]['coop_rate']} "
                             f"| {res[k]['coop_rate']} | {base[k]['invalid_rate']} | {res[k]['invalid_rate']} |\n")
        except Exception:
            save(rd / "error.txt", traceback.format_exc())
            print(f"!! {run_id(run)} failed, see {rd / 'error.txt'}; continuing", flush=True)

    pending = []
    for run in cfg["runs"]:
        if (out / "train" / cfg["name"] / run_id(run) / "summary.json").exists():
            print(f"skip {run_id(run)}: already done")
        else:
            pending.append(run)
    print(f"launching {len(pending)} runs", flush=True)
    with ThreadPoolExecutor(max_workers=max(1, len(pending))) as pool:
        list(pool.map(pipeline, pending))

