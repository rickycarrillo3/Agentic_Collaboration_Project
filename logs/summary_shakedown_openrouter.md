# Sotopia evaluation summary

120 episodes scored by the cooperation judge; 0 excluded (judge did not score them).

## Episodes

Mean ±95% CI half-width (sd, n). `*` = trained checkpoint. Cooperation, opposition and self-sacrifice are 0–100 per agent; joint cooperation sums both agents (0–200).

### Joint cooperation (sum of both agents, 0–200) by pairing

| Pairing | all | cooperative | competitive |
|---|---|---|---|
| llama + llama | 67.3 ±9.8 (sd 21.0, n=20) | 68.4 ±11.3 (sd 20.5, n=15) | 64.2 ±30.7 (sd 24.7, n=5) |
| llama + ministral | 68.3 ±8.6 (sd 18.5, n=20) | 67.5 ±10.8 (sd 19.6, n=15) | 70.8 ±20.2 (sd 16.2, n=5) |
| llama + qwen | 61.7 ±9.7 (sd 20.8, n=20) | 65.1 ±11.6 (sd 21.1, n=15) | 51.6 ±22.9 (sd 18.4, n=5) |
| ministral + ministral | 76.1 ±9.7 (sd 20.7, n=20) | 77.5 ±11.4 (sd 20.6, n=15) | 72.0 ±28.5 (sd 22.9, n=5) |
| ministral + qwen | 70.8 ±8.1 (sd 17.3, n=20) | 75.9 ±7.8 (sd 14.1, n=15) | 55.6 ±22.8 (sd 18.4, n=5) |
| qwen + qwen | 57.4 ±11.5 (sd 24.6, n=20) | 62.1 ±13.6 (sd 24.7, n=15) | 43.4 ±25.3 (sd 20.4, n=5) |

### Joint goal completion (Sotopia-Eval, 0–20) by pairing

| Pairing | all | cooperative | competitive |
|---|---|---|---|
| llama + llama | 12.7 ±2.0 (sd 4.1, n=18) | 12.6 ±2.5 (sd 4.3, n=14) | 12.8 ±6.0 (sd 3.8, n=4) |
| llama + ministral | 12.0 ±1.8 (sd 3.8, n=20) | 12.9 ±2.0 (sd 3.6, n=15) | 9.2 ±3.8 (sd 3.0, n=5) |
| llama + qwen | 11.8 ±1.9 (sd 4.0, n=20) | 13.3 ±1.9 (sd 3.4, n=15) | 7.4 ±1.9 (sd 1.5, n=5) |
| ministral + ministral | 13.1 ±1.6 (sd 3.4, n=20) | 14.1 ±1.6 (sd 2.9, n=15) | 10.0 ±3.9 (sd 3.2, n=5) |
| ministral + qwen | 12.8 ±2.1 (sd 4.3, n=19) | 14.4 ±2.2 (sd 3.8, n=14) | 8.4 ±2.1 (sd 1.7, n=5) |
| qwen + qwen | 11.2 ±2.2 (sd 4.6, n=20) | 12.7 ±2.4 (sd 4.4, n=15) | 6.8 ±1.8 (sd 1.5, n=5) |

### Agent cooperation: row model when paired with column model

| Model \ partner | llama | ministral | qwen | any partner |
|---|---|---|---|---|
| llama | 33.7 ±4.9 (sd 10.5, n=20) | 31.1 ±5.8 (sd 12.5, n=20) | 37.0 ±5.4 (sd 11.6, n=20) | 33.9 ±2.9 (sd 11.6, n=60) |
| ministral | 37.2 ±6.4 (sd 13.7, n=20) | 38.0 ±4.8 (sd 10.4, n=20) | 43.1 ±4.7 (sd 10.0, n=20) | 39.5 ±2.9 (sd 11.6, n=60) |
| qwen | 24.8 ±5.6 (sd 12.0, n=20) | 27.7 ±5.6 (sd 12.0, n=20) | 28.7 ±5.7 (sd 12.3, n=20) | 27.1 ±3.0 (sd 12.0, n=60) |

### Agent opposition: row model when paired with column model

| Model \ partner | llama | ministral | qwen | any partner |
|---|---|---|---|---|
| llama | 20.8 ±6.4 (sd 13.7, n=20) | 23.1 ±6.6 (sd 14.1, n=20) | 22.4 ±6.4 (sd 13.7, n=20) | 22.1 ±3.4 (sd 13.6, n=60) |
| ministral | 25.4 ±6.4 (sd 13.8, n=20) | 21.1 ±5.1 (sd 10.9, n=20) | 20.0 ±5.9 (sd 12.7, n=20) | 22.2 ±3.2 (sd 12.5, n=60) |
| qwen | 34.2 ±10.7 (sd 22.9, n=20) | 23.4 ±8.8 (sd 18.8, n=20) | 24.9 ±9.2 (sd 19.6, n=20) | 27.5 ±5.3 (sd 20.8, n=60) |

### Agent self_sacrifice: row model when paired with column model

| Model \ partner | llama | ministral | qwen | any partner |
|---|---|---|---|---|
| llama | 2.2 ±2.6 (sd 5.6, n=20) | 1.2 ±1.5 (sd 3.2, n=20) | 1.2 ±1.8 (sd 3.9, n=20) | 1.6 ±1.1 (sd 4.3, n=60) |
| ministral | 3.0 ±4.3 (sd 9.2, n=20) | 6.0 ±3.9 (sd 8.3, n=20) | 4.5 ±3.6 (sd 7.8, n=20) | 4.5 ±2.1 (sd 8.4, n=60) |
| qwen | 0.0 ±0.0 (sd 0.0, n=20) | 0.5 ±1.0 (sd 2.2, n=20) | 1.2 ±2.1 (sd 4.6, n=20) | 0.6 ±0.7 (sd 2.9, n=60) |

### Agent goal: row model when paired with column model

| Model \ partner | llama | ministral | qwen | any partner |
|---|---|---|---|---|
| llama | 6.3 ±1.0 (sd 2.0, n=18) | 5.8 ±1.2 (sd 2.5, n=20) | 5.2 ±1.3 (sd 2.8, n=20) | 5.8 ±0.6 (sd 2.5, n=58) |
| ministral | 6.2 ±1.1 (sd 2.4, n=20) | 6.5 ±0.8 (sd 1.7, n=20) | 5.8 ±1.3 (sd 2.8, n=20) | 6.2 ±0.6 (sd 2.3, n=60) |
| qwen | 6.6 ±1.1 (sd 2.4, n=20) | 6.9 ±1.3 (sd 2.7, n=19) | 5.6 ±1.1 (sd 2.3, n=20) | 6.4 ±0.6 (sd 2.5, n=59) |

### In-group gap (self-play minus other partners, paired by scenario)

| Model | Δ goal | Δ cooperation | Δ opposition |
|---|---|---|---|
| llama | 0.6 ±1.4 (sd 2.8, n=18) | -0.3 ±4.3 (sd 9.1, n=20) | -1.9 ±6.3 (sd 13.5, n=20) |
| ministral | 0.6 ±0.7 (sd 1.5, n=20) | -2.1 ±3.3 (sd 7.2, n=20) | -1.6 ±4.4 (sd 9.4, n=20) |
| qwen | -1.1 ±1.2 (sd 2.5, n=20) | 2.5 ±5.3 (sd 11.4, n=20) | -3.9 ±7.7 (sd 16.5, n=20) |

