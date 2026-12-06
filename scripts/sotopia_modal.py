"""Run one hosted SOTOPIA pilot on Modal and save the result locally."""

import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import modal


KEY_NAME = "OPENROUTER_API_KEY"
AGENT_MODEL = "qwen/qwen3.5-9b"
JUDGE_MODEL = "anthropic/claude-opus-5.5"
SCRIPT_DIR = Path(__file__).resolve().parent

app = modal.App("sotopia-baseline")
image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_pip_install("sotopia==0.1.5", "litellm==1.80.0")
    .add_local_file(SCRIPT_DIR / "sotopia_baseline.py", "/root/sotopia_baseline.py")
    .add_local_file(SCRIPT_DIR / "cooperation_rubric.txt", "/root/cooperation_rubric.txt")
)


@app.function(image=image, cpu=0.5, memory=512, timeout=240)
def run_episode(model: str, judge: str) -> dict:
    import sys

    sys.path.insert(0, "/root")
    from sotopia_baseline import run_hosted

    return asyncio.run(run_hosted(model, judge))


@app.local_entrypoint()
def main(
    model: str = AGENT_MODEL,
    judge: str = JUDGE_MODEL,
    output_dir: str = "runs",
    secret_name: str = "",
):
    """Save the episode, judge prompt, and cooperation score under output_dir."""
    output_root = Path(output_dir).expanduser()
    output_root.mkdir(parents=True, exist_ok=True)

    from dotenv import dotenv_values

    env_path = SCRIPT_DIR.parent / ".env"
    local_key = os.getenv(KEY_NAME) or dotenv_values(env_path).get(KEY_NAME)
    if local_key and local_key.startswith("sk-or-v1-") and not secret_name:
        secret = modal.Secret.from_dict({KEY_NAME: local_key})
    else:
        secret = modal.Secret.from_name(secret_name or "openrouter", required_keys=[KEY_NAME])
    result = run_episode.with_options(secrets=[secret]).remote(model, judge)

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    run_dir = output_root / f"handoff-modal-{stamp}"
    run_dir.mkdir()
    for key in ("episode", "cooperation"):
        payload = json.dumps(result[key], indent=2, ensure_ascii=False)
        (run_dir / f"{key}.json").write_text(f"{payload}\n", encoding="utf-8")
    (run_dir / "judge_prompt.txt").write_text(result["judge_prompt"], encoding="utf-8")
    import sys

    sys.path.insert(0, str(SCRIPT_DIR))
    from render_run import write as write_transcript

    write_transcript(run_dir)
    print(f"Feasible shared commitment: {result['episode']['feasible_shared_commitment']}")
    rating = result["cooperation"]
    print(f"Opus cooperation: {rating['ratings']['C']['score']}/4")
    print(f"Expected scores on both sanity checks: {rating['calibration_passed']}")
    print(f"Modal result saved in {run_dir} (readable: transcript.md)")
