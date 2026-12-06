# Base vs trained qwen (coop_long) (coop-judge-v2)

Episodes scored: base 200, trained 80; excluded 0.

## qwen (coop_long)'s own scores

### cooperation

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.8 ±8.7 (sd 18.6, n=20) | 56.4 ±9.2 (sd 19.6, n=20) | 3.6 ±6.1 (sd 13.0, n=20) |
| olmo | 56.5 ±8.8 (sd 18.9, n=20) | 53.7 ±9.4 (sd 20.0, n=20) | -2.8 ±7.7 (sd 16.5, n=20) |
| ministral | 53.5 ±8.1 (sd 17.4, n=20) | 55.1 ±7.6 (sd 16.3, n=20) | 1.6 ±7.1 (sd 15.2, n=20) |
| granite | 51.2 ±8.9 (sd 18.9, n=20) | 56.9 ±7.6 (sd 16.2, n=20) | 5.7 ±6.3 (sd 13.5, n=20) |
| all | 53.5 ±4.0 (sd 18.2, n=80) | 55.5 ±3.9 (sd 17.8, n=80) | 2.0 ±3.2 (sd 14.7, n=80) |

### partner_understanding

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.5 ±6.8 (sd 14.6, n=20) | 56.1 ±7.2 (sd 15.4, n=20) | 3.6 ±4.9 (sd 10.5, n=20) |
| olmo | 52.9 ±7.1 (sd 15.2, n=20) | 52.8 ±7.2 (sd 15.5, n=20) | -0.1 ±5.6 (sd 12.0, n=20) |
| ministral | 52.7 ±6.8 (sd 14.5, n=20) | 55.9 ±5.6 (sd 11.9, n=20) | 3.2 ±6.3 (sd 13.4, n=20) |
| granite | 48.5 ±7.1 (sd 15.2, n=20) | 53.4 ±6.0 (sd 12.9, n=20) | 4.9 ±6.7 (sd 14.3, n=20) |
| all | 51.7 ±3.2 (sd 14.7, n=80) | 54.5 ±3.0 (sd 13.8, n=80) | 2.9 ±2.7 (sd 12.5, n=80) |

### accommodation

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.2 ±8.8 (sd 18.9, n=20) | 55.5 ±9.6 (sd 20.5, n=20) | 3.3 ±5.8 (sd 12.3, n=20) |
| olmo | 55.0 ±8.5 (sd 18.2, n=20) | 52.7 ±9.0 (sd 19.2, n=20) | -2.4 ±6.9 (sd 14.8, n=20) |
| ministral | 51.8 ±8.0 (sd 17.2, n=20) | 53.6 ±7.3 (sd 15.5, n=20) | 1.9 ±6.4 (sd 13.7, n=20) |
| granite | 48.2 ±8.5 (sd 18.2, n=20) | 53.6 ±7.5 (sd 16.0, n=20) | 5.4 ±6.2 (sd 13.3, n=20) |
| all | 51.8 ±3.9 (sd 17.9, n=80) | 53.9 ±3.9 (sd 17.6, n=80) | 2.1 ±3.0 (sd 13.6, n=80) |

### collaborative_problem_solving

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.9 ±8.8 (sd 18.9, n=20) | 54.1 ±8.9 (sd 19.1, n=20) | 2.2 ±6.6 (sd 14.2, n=20) |
| olmo | 56.6 ±9.1 (sd 19.5, n=20) | 54.9 ±9.3 (sd 19.9, n=20) | -1.8 ±8.0 (sd 17.2, n=20) |
| ministral | 52.4 ±8.8 (sd 18.7, n=20) | 56.1 ±7.9 (sd 17.0, n=20) | 3.8 ±8.2 (sd 17.4, n=20) |
| granite | 51.6 ±8.8 (sd 18.8, n=20) | 57.9 ±8.3 (sd 17.7, n=20) | 6.2 ±7.0 (sd 15.1, n=20) |
| all | 53.1 ±4.1 (sd 18.7, n=80) | 55.8 ±4.0 (sd 18.2, n=80) | 2.6 ±3.5 (sd 16.0, n=80) |

### costly_cooperation

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 22.0 ±5.9 (sd 11.0, n=16) | 25.0 ±4.0 (sd 5.9, n=11) | 1.8 ±7.5 (sd 9.7, n=9) |
| olmo | 21.2 ±6.4 (sd 10.0, n=12) | 22.0 ±8.7 (sd 12.9, n=11) | 0.2 ±4.7 (sd 6.2, n=9) |
| ministral | 19.2 ±6.5 (sd 9.1, n=10) | 21.4 ±8.2 (sd 12.3, n=11) | 5.3 ±7.3 (sd 9.5, n=9) |
| granite | 15.6 ±10.6 (sd 12.7, n=8) | 21.2 ±7.6 (sd 4.8, n=4) | 1.7 ±31.2 (sd 12.6, n=3) |
| all | 20.1 ±3.1 (sd 10.6, n=46) | 22.6 ±3.3 (sd 10.1, n=37) | 2.4 ±3.3 (sd 8.8, n=30) |

## The partner's scores (does the partner cooperate more?)

### cooperation

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.8 ±8.7 (sd 18.6, n=20) | 54.8 ±10.4 (sd 22.2, n=20) | 2.0 ±8.7 (sd 18.7, n=20) |
| olmo | 63.4 ±6.8 (sd 14.5, n=20) | 60.0 ±7.7 (sd 16.5, n=20) | -3.5 ±7.4 (sd 15.8, n=20) |
| ministral | 64.1 ±7.9 (sd 16.9, n=20) | 60.3 ±7.6 (sd 16.2, n=20) | -3.8 ±4.6 (sd 9.8, n=20) |
| granite | 68.2 ±5.0 (sd 10.8, n=20) | 69.7 ±4.4 (sd 9.4, n=20) | 1.5 ±4.8 (sd 10.3, n=20) |
| all | 62.1 ±3.6 (sd 16.2, n=80) | 61.2 ±3.8 (sd 17.2, n=80) | -0.9 ±3.1 (sd 14.2, n=80) |

### partner_understanding

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.5 ±6.8 (sd 14.6, n=20) | 55.8 ±8.0 (sd 17.0, n=20) | 3.2 ±6.0 (sd 12.9, n=20) |
| olmo | 60.0 ±6.5 (sd 13.9, n=20) | 57.2 ±6.4 (sd 13.7, n=20) | -2.8 ±7.1 (sd 15.1, n=20) |
| ministral | 61.0 ±6.6 (sd 14.2, n=20) | 58.6 ±6.6 (sd 14.1, n=20) | -2.5 ±3.6 (sd 7.7, n=20) |
| granite | 63.0 ±4.5 (sd 9.7, n=20) | 64.2 ±4.0 (sd 8.7, n=20) | 1.1 ±3.6 (sd 7.6, n=20) |
| all | 59.1 ±3.0 (sd 13.6, n=80) | 59.0 ±3.0 (sd 13.8, n=80) | -0.2 ±2.5 (sd 11.4, n=80) |

### accommodation

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.2 ±8.8 (sd 18.9, n=20) | 55.2 ±10.3 (sd 22.0, n=20) | 3.0 ±8.3 (sd 17.7, n=20) |
| olmo | 63.0 ±6.7 (sd 14.3, n=20) | 61.0 ±8.0 (sd 17.0, n=20) | -2.0 ±7.2 (sd 15.4, n=20) |
| ministral | 63.5 ±7.6 (sd 16.2, n=20) | 61.8 ±7.3 (sd 15.6, n=20) | -1.8 ±4.3 (sd 9.1, n=20) |
| granite | 69.0 ±4.7 (sd 10.0, n=20) | 70.2 ±4.9 (sd 10.4, n=20) | 1.1 ±4.3 (sd 9.2, n=20) |
| all | 62.0 ±3.5 (sd 16.1, n=80) | 62.0 ±3.8 (sd 17.3, n=80) | 0.1 ±2.9 (sd 13.3, n=80) |

### collaborative_problem_solving

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.9 ±8.8 (sd 18.9, n=20) | 52.4 ±10.3 (sd 22.1, n=20) | 0.5 ±9.0 (sd 19.2, n=20) |
| olmo | 62.6 ±6.5 (sd 14.0, n=20) | 58.2 ±7.3 (sd 15.6, n=20) | -4.4 ±6.6 (sd 14.2, n=20) |
| ministral | 62.6 ±7.9 (sd 16.9, n=20) | 59.5 ±6.7 (sd 14.3, n=20) | -3.1 ±5.0 (sd 10.7, n=20) |
| granite | 65.9 ±4.9 (sd 10.5, n=20) | 67.1 ±4.9 (sd 10.4, n=20) | 1.2 ±5.3 (sd 11.3, n=20) |
| all | 60.8 ±3.5 (sd 16.0, n=80) | 59.3 ±3.7 (sd 16.7, n=80) | -1.5 ±3.1 (sd 14.2, n=80) |

### costly_cooperation

| partner | base qwen | qwen coop_long | Δ paired by scenario |
|---|---|---|---|
| qwen | 22.0 ±5.9 (sd 11.0, n=16) | 38.4 ±13.5 (sd 16.2, n=8) | 12.1 ±15.9 (sd 19.0, n=8) |
| olmo | 22.2 ±5.6 (sd 8.9, n=12) | 23.0 ±6.2 (sd 11.1, n=15) | 0.7 ±7.1 (sd 10.5, n=11) |
| ministral | 32.1 ±7.2 (sd 11.4, n=12) | 31.0 ±8.5 (sd 15.4, n=15) | 1.5 ±15.1 (sd 21.1, n=10) |
| granite | 31.1 ±8.8 (sd 15.2, n=14) | 34.3 ±9.7 (sd 14.5, n=11) | -0.8 ±7.2 (sd 10.0, n=10) |
| all | 26.6 ±3.3 (sd 12.5, n=54) | 30.5 ±4.1 (sd 14.8, n=49) | 2.9 ±4.9 (sd 15.8, n=39) |

