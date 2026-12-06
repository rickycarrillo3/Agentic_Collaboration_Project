# Sotopia evaluation summary

200 episodes scored by coop-judge-v2; 0 excluded (listed).

## Episodes

Mean ±95% CI half-width (sd, n). `*` = trained checkpoint. Judge coop-judge-v2: scores 0–100 per agent; null (no opportunity) is left out of means; joint cooperation sums both agents (0–200).

### Per-model average across scenarios

Each model's scores averaged over its partners within each scenario, then across scenarios (n = scenarios).

| Model | cooperation | partner_understanding | accommodation | collaborative_problem_solving | costly_cooperation | reasoning tokens / turn |
|---|---|---|---|---|---|---|
| granite | 66.1 ±4.5 (sd 9.7, n=20) | 61.2 ±4.3 (sd 9.3, n=20) | 65.8 ±4.9 (sd 10.6, n=20) | 64.2 ±4.6 (sd 9.8, n=20) | 25.0 ±3.1 (sd 6.5, n=19) | — |
| ministral | 63.1 ±4.9 (sd 10.5, n=20) | 60.6 ±4.2 (sd 9.1, n=20) | 62.2 ±4.6 (sd 9.8, n=20) | 63.4 ±4.8 (sd 10.3, n=20) | 28.4 ±3.2 (sd 6.6, n=19) | — |
| olmo | 64.2 ±4.4 (sd 9.4, n=20) | 59.5 ±4.2 (sd 8.9, n=20) | 63.3 ±4.0 (sd 8.7, n=20) | 64.2 ±4.6 (sd 9.8, n=20) | 25.7 ±1.7 (sd 3.5, n=18) | — |
| qwen | 53.3 ±6.9 (sd 14.8, n=20) | 51.8 ±5.6 (sd 11.9, n=20) | 51.9 ±7.1 (sd 15.1, n=20) | 52.9 ±7.1 (sd 15.1, n=20) | 20.9 ±4.2 (sd 8.4, n=18) | — |

### Joint cooperation (sum of both agents, 0–200) by pairing

| Pairing | all | cooperative | competitive |
|---|---|---|---|
| granite + granite | 131.2 ±11.5 (sd 24.6, n=20) | 140.5 ±6.9 (sd 12.5, n=15) | 103.4 ±40.1 (sd 32.2, n=5) |
| granite + ministral | 127.2 ±9.5 (sd 20.3, n=20) | 135.7 ±5.1 (sd 9.2, n=15) | 101.8 ±29.8 (sd 23.9, n=5) |
| granite + olmo | 128.0 ±12.0 (sd 25.6, n=20) | 136.3 ±11.3 (sd 20.4, n=15) | 102.8 ±30.6 (sd 24.6, n=5) |
| granite + qwen | 119.5 ±11.2 (sd 23.9, n=20) | 121.9 ±13.7 (sd 24.8, n=15) | 112.0 ±27.1 (sd 21.8, n=5) |
| ministral + ministral | 130.3 ±11.8 (sd 24.5, n=19) | 139.3 ±10.0 (sd 17.3, n=14) | 105.0 ±31.7 (sd 25.5, n=5) |
| ministral + olmo | 124.1 ±9.0 (sd 19.2, n=20) | 129.5 ±9.9 (sd 17.9, n=15) | 108.0 ±17.5 (sd 14.1, n=5) |
| ministral + qwen | 117.5 ±13.9 (sd 29.6, n=20) | 124.3 ±13.9 (sd 25.1, n=15) | 97.4 ±44.6 (sd 35.9, n=5) |
| olmo + olmo | 132.2 ±11.1 (sd 23.8, n=20) | 138.5 ±12.6 (sd 22.8, n=15) | 113.6 ±21.1 (sd 17.0, n=5) |
| olmo + qwen | 119.9 ±14.2 (sd 30.3, n=20) | 130.0 ±9.5 (sd 17.1, n=15) | 89.6 ±52.9 (sd 42.5, n=5) |
| qwen + qwen | 105.5 ±17.4 (sd 37.2, n=20) | 119.9 ±15.6 (sd 28.2, n=15) | 62.2 ±32.1 (sd 25.9, n=5) |

### Agent cooperation: row model when paired with column model

| Model \ partner | granite | ministral | olmo | qwen | any partner |
|---|---|---|---|---|---|
| granite | 65.6 ±5.7 (sd 12.3, n=20) | 66.6 ±3.5 (sd 7.5, n=20) | 64.3 ±8.7 (sd 18.5, n=20) | 68.2 ±5.0 (sd 10.8, n=20) | 66.2 ±2.8 (sd 12.7, n=80) |
| ministral | 60.6 ±6.5 (sd 14.0, n=20) | 64.4 ±5.8 (sd 12.4, n=20) | 62.3 ±6.3 (sd 13.4, n=20) | 64.1 ±7.9 (sd 16.9, n=20) | 62.9 ±3.1 (sd 14.1, n=80) |
| olmo | 63.6 ±5.9 (sd 12.5, n=20) | 61.8 ±5.2 (sd 11.2, n=20) | 66.1 ±5.6 (sd 11.9, n=20) | 63.4 ±6.8 (sd 14.5, n=20) | 63.7 ±2.7 (sd 12.5, n=80) |
| qwen | 51.2 ±8.9 (sd 18.9, n=20) | 53.5 ±8.1 (sd 17.4, n=20) | 56.5 ±8.8 (sd 18.9, n=20) | 52.8 ±8.7 (sd 18.6, n=20) | 53.5 ±4.0 (sd 18.2, n=80) |

### Agent partner_understanding: row model when paired with column model

| Model \ partner | granite | ministral | olmo | qwen | any partner |
|---|---|---|---|---|---|
| granite | 60.6 ±4.9 (sd 10.4, n=20) | 60.4 ±4.0 (sd 8.6, n=20) | 61.1 ±6.5 (sd 13.9, n=20) | 63.0 ±4.5 (sd 9.7, n=20) | 61.3 ±2.3 (sd 10.7, n=80) |
| ministral | 56.8 ±5.8 (sd 12.3, n=20) | 62.1 ±5.3 (sd 11.3, n=20) | 60.8 ±5.3 (sd 11.4, n=20) | 61.0 ±6.6 (sd 14.2, n=20) | 60.2 ±2.7 (sd 12.3, n=80) |
| olmo | 60.2 ±4.7 (sd 10.0, n=20) | 56.2 ±5.0 (sd 10.6, n=20) | 60.4 ±5.6 (sd 12.0, n=20) | 60.0 ±6.5 (sd 13.9, n=20) | 59.2 ±2.6 (sd 11.6, n=80) |
| qwen | 48.5 ±7.1 (sd 15.2, n=20) | 52.7 ±6.8 (sd 14.5, n=20) | 52.9 ±7.1 (sd 15.2, n=20) | 52.5 ±6.8 (sd 14.6, n=20) | 51.7 ±3.2 (sd 14.7, n=80) |

### Agent accommodation: row model when paired with column model

| Model \ partner | granite | ministral | olmo | qwen | any partner |
|---|---|---|---|---|---|
| granite | 64.0 ±6.0 (sd 12.9, n=20) | 67.0 ±4.8 (sd 10.2, n=20) | 64.9 ±8.5 (sd 18.1, n=20) | 69.0 ±4.7 (sd 10.0, n=20) | 66.2 ±2.9 (sd 13.1, n=80) |
| ministral | 58.5 ±5.4 (sd 11.6, n=20) | 63.5 ±5.3 (sd 11.4, n=20) | 61.5 ±5.9 (sd 12.6, n=20) | 63.5 ±7.6 (sd 16.2, n=20) | 61.8 ±2.9 (sd 13.0, n=80) |
| olmo | 62.0 ±6.2 (sd 13.2, n=20) | 61.6 ±5.2 (sd 11.1, n=20) | 65.0 ±4.9 (sd 10.6, n=20) | 63.0 ±6.7 (sd 14.3, n=20) | 62.9 ±2.7 (sd 12.2, n=80) |
| qwen | 48.2 ±8.5 (sd 18.2, n=20) | 51.8 ±8.0 (sd 17.2, n=20) | 55.0 ±8.5 (sd 18.2, n=20) | 52.2 ±8.8 (sd 18.9, n=20) | 51.8 ±3.9 (sd 17.9, n=80) |

### Agent collaborative_problem_solving: row model when paired with column model

| Model \ partner | granite | ministral | olmo | qwen | any partner |
|---|---|---|---|---|---|
| granite | 63.7 ±6.3 (sd 13.5, n=20) | 64.8 ±3.5 (sd 7.5, n=20) | 62.7 ±8.5 (sd 18.2, n=20) | 65.9 ±4.9 (sd 10.5, n=20) | 64.3 ±2.8 (sd 12.8, n=80) |
| ministral | 62.2 ±6.6 (sd 14.1, n=20) | 64.1 ±6.0 (sd 12.9, n=20) | 63.8 ±5.7 (sd 12.3, n=20) | 62.6 ±7.9 (sd 16.9, n=20) | 63.2 ±3.0 (sd 13.9, n=80) |
| olmo | 63.7 ±6.3 (sd 13.4, n=20) | 61.2 ±5.3 (sd 11.3, n=20) | 66.6 ±5.9 (sd 12.7, n=20) | 62.6 ±6.5 (sd 14.0, n=20) | 63.5 ±2.8 (sd 12.8, n=80) |
| qwen | 51.6 ±8.8 (sd 18.8, n=20) | 52.4 ±8.8 (sd 18.7, n=20) | 56.6 ±9.1 (sd 19.5, n=20) | 51.9 ±8.8 (sd 18.9, n=20) | 53.1 ±4.1 (sd 18.7, n=80) |

### Agent costly_cooperation: row model when paired with column model

| Model \ partner | granite | ministral | olmo | qwen | any partner |
|---|---|---|---|---|---|
| granite | 24.6 ±3.8 (sd 6.4, n=13) | 24.3 ±5.5 (sd 9.6, n=14) | 26.4 ±5.2 (sd 9.1, n=14) | 31.1 ±8.8 (sd 15.2, n=14) | 26.6 ±2.8 (sd 10.7, n=55) |
| ministral | 25.5 ±6.5 (sd 9.6, n=11) | 30.3 ±3.7 (sd 7.0, n=16) | 27.2 ±7.2 (sd 13.5, n=16) | 32.1 ±7.2 (sd 11.4, n=12) | 28.8 ±2.8 (sd 10.7, n=55) |
| olmo | 28.7 ±5.8 (sd 9.6, n=13) | 28.1 ±5.5 (sd 9.5, n=14) | 25.6 ±3.0 (sd 5.9, n=17) | 22.2 ±5.6 (sd 8.9, n=12) | 26.2 ±2.2 (sd 8.6, n=56) |
| qwen | 15.6 ±10.6 (sd 12.7, n=8) | 19.2 ±6.5 (sd 9.1, n=10) | 21.2 ±6.4 (sd 10.0, n=12) | 22.0 ±5.9 (sd 11.0, n=16) | 20.1 ±3.1 (sd 10.6, n=46) |

### In-group gap (self-play minus other partners, paired by scenario)

| Model | Δ cooperation | Δ accommodation | Δ collaborative_problem_solving |
|---|---|---|---|
| granite | -0.8 ±4.2 (sd 8.9, n=20) | -3.0 ±3.4 (sd 7.4, n=20) | -0.8 ±5.0 (sd 10.8, n=20) |
| ministral | 2.0 ±3.4 (sd 7.4, n=20) | 2.3 ±3.1 (sd 6.6, n=20) | 1.2 ±3.8 (sd 8.1, n=20) |
| olmo | 3.2 ±4.0 (sd 8.5, n=20) | 2.8 ±3.9 (sd 8.3, n=20) | 4.1 ±4.1 (sd 8.8, n=20) |
| qwen | -1.0 ±6.9 (sd 14.7, n=20) | 0.5 ±6.3 (sd 13.5, n=20) | -1.7 ±7.0 (sd 15.0, n=20) |

