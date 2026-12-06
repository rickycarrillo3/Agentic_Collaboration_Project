# Base vs trained ministral (coop-judge-v2)

Episodes scored: base 200, trained 80; excluded 0.

## ministral's own scores

### cooperation

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 64.1 ±7.9 (sd 16.9, n=20) | 62.2 ±7.5 (sd 16.0, n=20) | -1.9 ±4.6 (sd 9.8, n=20) |
| olmo | 62.3 ±6.3 (sd 13.4, n=20) | 67.1 ±7.1 (sd 15.2, n=20) | 4.8 ±4.8 (sd 10.3, n=20) |
| ministral | 64.4 ±5.8 (sd 12.4, n=20) | 65.2 ±5.6 (sd 12.1, n=20) | 0.8 ±4.1 (sd 8.7, n=20) |
| granite | 60.6 ±6.5 (sd 14.0, n=20) | 67.4 ±3.0 (sd 6.5, n=20) | 6.8 ±6.9 (sd 14.8, n=20) |
| all | 62.9 ±3.1 (sd 14.1, n=80) | 65.5 ±2.8 (sd 12.9, n=80) | 2.6 ±2.5 (sd 11.4, n=80) |

### partner_understanding

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 61.0 ±6.6 (sd 14.2, n=20) | 59.4 ±6.4 (sd 13.6, n=20) | -1.6 ±3.6 (sd 7.7, n=20) |
| olmo | 60.8 ±5.3 (sd 11.4, n=20) | 64.5 ±5.5 (sd 11.8, n=20) | 3.7 ±4.2 (sd 8.9, n=20) |
| ministral | 62.1 ±5.3 (sd 11.3, n=20) | 62.0 ±4.9 (sd 10.4, n=20) | -0.0 ±3.7 (sd 7.9, n=20) |
| granite | 56.8 ±5.8 (sd 12.3, n=20) | 61.6 ±3.3 (sd 7.0, n=20) | 4.8 ±5.6 (sd 12.1, n=20) |
| all | 60.2 ±2.7 (sd 12.3, n=80) | 61.9 ±2.4 (sd 10.9, n=80) | 1.7 ±2.1 (sd 9.5, n=80) |

### accommodation

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 63.5 ±7.6 (sd 16.2, n=20) | 62.2 ±7.5 (sd 16.1, n=20) | -1.3 ±4.3 (sd 9.3, n=20) |
| olmo | 61.5 ±5.9 (sd 12.6, n=20) | 66.7 ±6.9 (sd 14.8, n=20) | 5.2 ±4.7 (sd 10.1, n=20) |
| ministral | 63.5 ±5.3 (sd 11.4, n=20) | 63.8 ±5.9 (sd 12.6, n=20) | 0.3 ±3.9 (sd 8.3, n=20) |
| granite | 58.5 ±5.4 (sd 11.6, n=20) | 66.2 ±3.0 (sd 6.3, n=20) | 7.7 ±6.0 (sd 12.9, n=20) |
| all | 61.8 ±2.9 (sd 13.0, n=80) | 64.7 ±2.8 (sd 12.9, n=80) | 2.9 ±2.4 (sd 10.7, n=80) |

### collaborative_problem_solving

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 62.6 ±7.9 (sd 16.9, n=20) | 60.3 ±7.5 (sd 16.2, n=20) | -2.4 ±5.4 (sd 11.5, n=20) |
| olmo | 63.8 ±5.7 (sd 12.3, n=20) | 67.3 ±7.2 (sd 15.4, n=20) | 3.5 ±5.4 (sd 11.6, n=20) |
| ministral | 64.1 ±6.0 (sd 12.9, n=20) | 64.3 ±5.9 (sd 12.6, n=20) | 0.2 ±4.9 (sd 10.5, n=20) |
| granite | 62.2 ±6.6 (sd 14.1, n=20) | 68.5 ±3.1 (sd 6.6, n=20) | 6.3 ±6.7 (sd 14.4, n=20) |
| all | 63.2 ±3.0 (sd 13.9, n=80) | 65.1 ±2.9 (sd 13.4, n=80) | 1.9 ±2.7 (sd 12.3, n=80) |

### costly_cooperation

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 32.1 ±7.2 (sd 11.4, n=12) | 31.5 ±9.7 (sd 14.4, n=11) | 2.7 ±10.2 (sd 14.2, n=10) |
| olmo | 27.2 ±7.2 (sd 13.5, n=16) | 24.2 ±4.1 (sd 7.7, n=16) | -2.4 ±6.9 (sd 11.9, n=14) |
| ministral | 30.3 ±3.7 (sd 7.0, n=16) | 26.2 ±4.1 (sd 6.8, n=13) | -6.1 ±8.2 (sd 12.2, n=11) |
| granite | 25.5 ±6.5 (sd 9.6, n=11) | 28.6 ±5.5 (sd 10.3, n=16) | 2.5 ±6.3 (sd 9.4, n=11) |
| all | 28.8 ±2.8 (sd 10.7, n=55) | 27.3 ±2.6 (sd 10.0, n=56) | -1.0 ±3.5 (sd 12.1, n=46) |

## The partner's scores (does the partner cooperate more?)

### cooperation

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 53.5 ±8.1 (sd 17.4, n=20) | 53.6 ±7.9 (sd 16.8, n=20) | 0.2 ±6.5 (sd 14.0, n=20) |
| olmo | 61.8 ±5.2 (sd 11.2, n=20) | 68.3 ±4.7 (sd 10.0, n=20) | 6.5 ±6.7 (sd 14.3, n=20) |
| ministral | 64.4 ±5.8 (sd 12.4, n=20) | 63.5 ±7.4 (sd 15.8, n=20) | -0.9 ±4.9 (sd 10.5, n=20) |
| granite | 66.6 ±3.5 (sd 7.5, n=20) | 70.4 ±2.3 (sd 4.8, n=20) | 3.8 ±4.4 (sd 9.4, n=20) |
| all | 61.6 ±2.9 (sd 13.4, n=80) | 64.0 ±3.1 (sd 14.1, n=80) | 2.4 ±2.7 (sd 12.4, n=80) |

### partner_understanding

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.7 ±6.8 (sd 14.5, n=20) | 53.3 ±6.3 (sd 13.4, n=20) | 0.6 ±5.2 (sd 11.1, n=20) |
| olmo | 56.2 ±5.0 (sd 10.6, n=20) | 63.3 ±4.3 (sd 9.2, n=20) | 7.0 ±6.3 (sd 13.5, n=20) |
| ministral | 62.1 ±5.3 (sd 11.3, n=20) | 61.0 ±5.9 (sd 12.7, n=20) | -1.1 ±4.8 (sd 10.4, n=20) |
| granite | 60.4 ±4.0 (sd 8.6, n=20) | 63.1 ±2.4 (sd 5.1, n=20) | 2.8 ±4.7 (sd 10.0, n=20) |
| all | 57.8 ±2.6 (sd 11.8, n=80) | 60.2 ±2.5 (sd 11.2, n=80) | 2.3 ±2.5 (sd 11.5, n=80) |

### accommodation

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.8 ±8.0 (sd 17.2, n=20) | 52.0 ±8.1 (sd 17.3, n=20) | 0.2 ±5.8 (sd 12.4, n=20) |
| olmo | 61.6 ±5.2 (sd 11.1, n=20) | 67.8 ±4.4 (sd 9.5, n=20) | 6.1 ±6.9 (sd 14.7, n=20) |
| ministral | 63.5 ±5.3 (sd 11.4, n=20) | 63.0 ±6.8 (sd 14.5, n=20) | -0.5 ±4.6 (sd 9.9, n=20) |
| granite | 67.0 ±4.8 (sd 10.2, n=20) | 70.5 ±2.7 (sd 5.7, n=20) | 3.6 ±4.4 (sd 9.5, n=20) |
| all | 61.0 ±3.0 (sd 13.8, n=80) | 63.3 ±3.1 (sd 14.2, n=80) | 2.4 ±2.6 (sd 11.9, n=80) |

### collaborative_problem_solving

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.4 ±8.8 (sd 18.7, n=20) | 53.3 ±8.5 (sd 18.2, n=20) | 0.9 ±8.0 (sd 17.0, n=20) |
| olmo | 61.2 ±5.3 (sd 11.3, n=20) | 67.0 ±5.0 (sd 10.7, n=20) | 5.8 ±6.4 (sd 13.6, n=20) |
| ministral | 64.1 ±6.0 (sd 12.9, n=20) | 63.9 ±6.6 (sd 14.2, n=20) | -0.2 ±4.8 (sd 10.2, n=20) |
| granite | 64.8 ±3.5 (sd 7.5, n=20) | 68.6 ±3.0 (sd 6.4, n=20) | 3.8 ±5.1 (sd 11.0, n=20) |
| all | 60.6 ±3.0 (sd 13.9, n=80) | 63.2 ±3.1 (sd 14.2, n=80) | 2.6 ±2.9 (sd 13.2, n=80) |

### costly_cooperation

| partner | base ministral | trained ministral | Δ paired by scenario |
|---|---|---|---|
| qwen | 19.2 ±6.5 (sd 9.1, n=10) | 22.1 ±6.7 (sd 10.5, n=12) | 1.6 ±8.6 (sd 10.3, n=8) |
| olmo | 28.1 ±5.5 (sd 9.5, n=14) | 32.8 ±9.3 (sd 14.7, n=12) | 5.0 ±11.6 (sd 17.3, n=11) |
| ministral | 30.3 ±3.7 (sd 7.0, n=16) | 25.6 ±5.2 (sd 9.8, n=16) | -5.3 ±5.6 (sd 10.2, n=15) |
| granite | 24.3 ±5.5 (sd 9.6, n=14) | 27.7 ±5.6 (sd 9.3, n=13) | 2.3 ±9.3 (sd 13.8, n=11) |
| all | 26.1 ±2.5 (sd 9.4, n=54) | 26.9 ±3.1 (sd 11.4, n=53) | 0.3 ±3.9 (sd 13.4, n=45) |

