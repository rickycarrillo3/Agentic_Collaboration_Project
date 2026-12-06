# Volunteer's Dilemma results

Two players, 3 rounds, simultaneous moves, a short message allowed each round. Payoffs: benefit 5 if anyone volunteers, cost 2 to each volunteer, 0 if nobody volunteers.
20 games per pairing; neutral seat names ("Player A"/"Player B"). Trained = `short2` one-shot PD coop LoRA (lambda=1).
All replies parsed (invalid rate 0, except Granite vs trained Qwen and Ministral vs trained OLMo: 2% each).

Volunteer rate of the ROW model when playing the COLUMN model ("-" = not run, diagonal = self-play):

| row vs column | base Qwen | trained Qwen | base OLMo | trained OLMo | Ministral | Granite |
|---|---|---|---|---|---|---|
| **base Qwen** | 68% | 47% | 43% | 47% | 58% | 53% |
| **trained Qwen** | 98% | 100% | 100% | 100% | 100% | 92% |
| **base OLMo** | 87% | 97% | 90% | 95% | - | - |
| **trained OLMo** | 97% | 95% | 93% | 99% | 97% | 97% |
| **Ministral** | 85% | 88% | - | 92% | - | - |
| **Granite** | 83% | 87% | - | 93% | - | - |

Sources: `20261206_174431` (Qwen rows/columns vs Ministral, Granite), `20261206_174950` (base OLMo), `20261206_175920` (trained OLMo vs Qwen and base OLMo), `20261206_180643` (trained OLMo vs Ministral, Granite; its self-play rerun gave 97%).
`20261206_172458` is the first Qwen-only 2x2 (base vs trained: 50% / 88%), same direction.

Reading: PD coop training makes models volunteer unconditionally (92-100%) against every partner. Base Qwen was the only model
that adapted (free-riding on generous partners); training removed that. Base OLMo, Ministral and Granite were already generous.
