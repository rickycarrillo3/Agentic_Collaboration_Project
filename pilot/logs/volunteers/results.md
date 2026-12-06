# Volunteer's Dilemma results

Rules: [rules.md](rules.md).

Two players, 3 rounds, simultaneous moves, a short message allowed each round. Payoffs: benefit 5 if anyone volunteers, cost 2 to each volunteer, 0 if nobody volunteers.
20 games per pairing; neutral seat names ("Player A"/"Player B"). Trained = `short2` one-shot PD coop LoRA (lambda=1) for each model, served through vLLM's LoRA path.
Invalid replies (counted as WAIT) at most 3%: Ministral 2-3% against several partners, Granite 2% vs trained Qwen and in self-play; 0 elsewhere.

Volunteer rate of the ROW model when playing the COLUMN model (diagonal = self-play):

| row vs column | base Qwen | trained Qwen | base OLMo | trained OLMo | base Ministral | trained Ministral | base Granite | trained Granite |
|---|---|---|---|---|---|---|---|---|
| **base Qwen** | 68% | 47% | 43% | 47% | 58% | 72% | 53% | 57% |
| **trained Qwen** | 98% | 100% | 100% | 100% | 100% | 100% | 92% | 97% |
| **base OLMo** | 87% | 97% | 90% | 95% | 90% | 92% | 97% | 92% |
| **trained OLMo** | 97% | 95% | 93% | 99% | 97% | 97% | 97% | 97% |
| **base Ministral** | 85% | 88% | 83% | 92% | 82% | 92% | 82% | 82% |
| **trained Ministral** | 98% | 100% | 100% | 100% | 100% | 100% | 100% | 100% |
| **base Granite** | 83% | 87% | 90% | 93% | 73% | 95% | 93% | 98% |
| **trained Granite** | 88% | 87% | 97% | 82% | 82% | 88% | 97% | 93% |

Sources: `20261206_174431` (Qwen rows/columns vs Ministral, Granite), `20261206_174950` (base OLMo), `20261206_175920` (trained OLMo vs Qwen and base OLMo), `20261206_180643` (trained OLMo vs Ministral, Granite; its self-play rerun gave 97%), `20261206_181401` (base OLMo, Ministral, Granite among themselves; base OLMo self-play rerun gave 94%), `20261206_181926` (trained Ministral and trained Granite vs everyone).
`20261206_172458` is the first Qwen-only 2x2 (base vs trained: 50% / 88%), same direction.

Reading: PD coop training makes models volunteer unconditionally (92-100%) against every partner. Base Qwen was the only model
that adapted (free-riding on generous partners); training removed that. Base OLMo, Ministral and Granite were already generous.
Trained Ministral volunteers 98-100% against everyone. Trained Granite barely moved (82-97%, like base Granite): its adapter is applied
(token logprobs differ from base) but changes little, consistent with base Granite already cooperating in the PD.
