# Base vs trained granite (coop-judge-v2)

Episodes scored: base 200, trained 80; excluded 0.

## granite's own scores

### cooperation

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 68.2 ±5.0 (sd 10.8, n=20) | 64.5 ±6.1 (sd 13.0, n=20) | -3.6 ±6.7 (sd 14.4, n=20) |
| olmo | 64.3 ±8.7 (sd 18.5, n=20) | 69.2 ±3.8 (sd 8.2, n=20) | 5.0 ±8.0 (sd 17.1, n=20) |
| ministral | 66.6 ±3.5 (sd 7.5, n=20) | 67.3 ±3.5 (sd 7.4, n=20) | 0.7 ±3.3 (sd 7.1, n=20) |
| granite | 65.6 ±5.7 (sd 12.3, n=20) | 68.2 ±5.0 (sd 10.6, n=20) | 2.5 ±7.4 (sd 15.9, n=20) |
| all | 66.2 ±2.8 (sd 12.7, n=80) | 67.3 ±2.2 (sd 10.0, n=80) | 1.1 ±3.1 (sd 14.3, n=80) |

### partner_understanding

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 63.0 ±4.5 (sd 9.7, n=20) | 59.7 ±5.6 (sd 12.0, n=20) | -3.4 ±5.0 (sd 10.6, n=20) |
| olmo | 61.1 ±6.5 (sd 13.9, n=20) | 62.6 ±3.8 (sd 8.0, n=20) | 1.5 ±5.5 (sd 11.7, n=20) |
| ministral | 60.4 ±4.0 (sd 8.6, n=20) | 60.6 ±3.8 (sd 8.1, n=20) | 0.3 ±4.2 (sd 9.0, n=20) |
| granite | 60.6 ±4.9 (sd 10.4, n=20) | 62.4 ±4.1 (sd 8.8, n=20) | 1.7 ±5.5 (sd 11.8, n=20) |
| all | 61.3 ±2.3 (sd 10.7, n=80) | 61.3 ±2.0 (sd 9.3, n=80) | 0.0 ±2.4 (sd 10.8, n=80) |

### accommodation

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 69.0 ±4.7 (sd 10.0, n=20) | 64.6 ±6.3 (sd 13.5, n=20) | -4.5 ±6.7 (sd 14.3, n=20) |
| olmo | 64.9 ±8.5 (sd 18.1, n=20) | 69.8 ±4.6 (sd 9.9, n=20) | 5.0 ±7.1 (sd 15.2, n=20) |
| ministral | 67.0 ±4.8 (sd 10.2, n=20) | 68.7 ±4.2 (sd 9.0, n=20) | 1.7 ±3.2 (sd 6.8, n=20) |
| granite | 64.0 ±6.0 (sd 12.9, n=20) | 65.8 ±4.9 (sd 10.6, n=20) | 1.8 ±7.1 (sd 15.1, n=20) |
| all | 66.2 ±2.9 (sd 13.1, n=80) | 67.2 ±2.4 (sd 10.9, n=80) | 1.0 ±3.0 (sd 13.5, n=80) |

### collaborative_problem_solving

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 65.9 ±4.9 (sd 10.5, n=20) | 60.9 ±6.4 (sd 13.6, n=20) | -5.0 ±7.0 (sd 14.9, n=20) |
| olmo | 62.7 ±8.5 (sd 18.2, n=20) | 66.2 ±4.5 (sd 9.5, n=20) | 3.5 ±8.3 (sd 17.8, n=20) |
| ministral | 64.8 ±3.5 (sd 7.5, n=20) | 63.9 ±3.5 (sd 7.5, n=20) | -0.9 ±3.4 (sd 7.3, n=20) |
| granite | 63.7 ±6.3 (sd 13.5, n=20) | 67.5 ±5.1 (sd 10.9, n=20) | 3.8 ±8.5 (sd 18.2, n=20) |
| all | 64.3 ±2.8 (sd 12.8, n=80) | 64.6 ±2.3 (sd 10.7, n=80) | 0.4 ±3.4 (sd 15.3, n=80) |

### costly_cooperation

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 31.1 ±8.8 (sd 15.2, n=14) | 25.6 ±10.1 (sd 13.1, n=9) | -3.6 ±22.3 (sd 24.1, n=7) |
| olmo | 26.4 ±5.2 (sd 9.1, n=14) | 26.2 ±6.4 (sd 10.0, n=12) | -1.5 ±10.4 (sd 14.5, n=10) |
| ministral | 24.3 ±5.5 (sd 9.6, n=14) | 29.2 ±6.3 (sd 10.4, n=13) | 4.7 ±11.2 (sd 16.7, n=11) |
| granite | 24.6 ±3.8 (sd 6.4, n=13) | 25.5 ±3.8 (sd 5.7, n=11) | 1.1 ±7.3 (sd 9.5, n=9) |
| all | 26.6 ±2.8 (sd 10.7, n=55) | 26.8 ±2.9 (sd 9.8, n=45) | 0.6 ±5.2 (sd 16.0, n=37) |

## The partner's scores (does the partner cooperate more?)

### cooperation

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.2 ±8.9 (sd 18.9, n=20) | 54.4 ±7.8 (sd 16.7, n=20) | 3.1 ±7.4 (sd 15.9, n=20) |
| olmo | 63.6 ±5.9 (sd 12.5, n=20) | 64.4 ±4.9 (sd 10.4, n=20) | 0.8 ±6.9 (sd 14.7, n=20) |
| ministral | 60.6 ±6.5 (sd 14.0, n=20) | 59.0 ±7.1 (sd 15.1, n=20) | -1.6 ±5.2 (sd 11.0, n=20) |
| granite | 65.6 ±5.7 (sd 12.3, n=20) | 71.0 ±3.3 (sd 7.2, n=20) | 5.5 ±5.1 (sd 11.0, n=20) |
| all | 60.3 ±3.4 (sd 15.4, n=80) | 62.2 ±3.1 (sd 14.1, n=80) | 1.9 ±2.9 (sd 13.3, n=80) |

### partner_understanding

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 48.5 ±7.1 (sd 15.2, n=20) | 53.0 ±5.3 (sd 11.3, n=20) | 4.5 ±6.5 (sd 13.9, n=20) |
| olmo | 60.2 ±4.7 (sd 10.0, n=20) | 57.4 ±5.2 (sd 11.1, n=20) | -2.9 ±6.1 (sd 13.0, n=20) |
| ministral | 56.8 ±5.8 (sd 12.3, n=20) | 55.5 ±5.8 (sd 12.3, n=20) | -1.3 ±5.5 (sd 11.7, n=20) |
| granite | 60.6 ±4.9 (sd 10.4, n=20) | 64.1 ±3.3 (sd 7.0, n=20) | 3.5 ±4.0 (sd 8.5, n=20) |
| all | 56.5 ±2.8 (sd 12.9, n=80) | 57.5 ±2.5 (sd 11.2, n=80) | 0.9 ±2.7 (sd 12.1, n=80) |

### accommodation

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 48.2 ±8.5 (sd 18.2, n=20) | 52.0 ±7.4 (sd 15.8, n=20) | 3.7 ±6.7 (sd 14.4, n=20) |
| olmo | 62.0 ±6.2 (sd 13.2, n=20) | 63.5 ±4.9 (sd 10.4, n=20) | 1.6 ±7.4 (sd 15.9, n=20) |
| ministral | 58.5 ±5.4 (sd 11.6, n=20) | 57.2 ±6.1 (sd 13.0, n=20) | -1.4 ±5.0 (sd 10.7, n=20) |
| granite | 64.0 ±6.0 (sd 12.9, n=20) | 70.8 ±3.6 (sd 7.7, n=20) | 6.8 ±5.3 (sd 11.3, n=20) |
| all | 58.2 ±3.3 (sd 15.2, n=80) | 60.9 ±3.0 (sd 13.8, n=80) | 2.7 ±2.9 (sd 13.3, n=80) |

### collaborative_problem_solving

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.6 ±8.8 (sd 18.8, n=20) | 53.9 ±8.7 (sd 18.6, n=20) | 2.2 ±7.5 (sd 16.1, n=20) |
| olmo | 63.7 ±6.3 (sd 13.4, n=20) | 64.2 ±5.1 (sd 10.9, n=20) | 0.6 ±7.1 (sd 15.3, n=20) |
| ministral | 62.2 ±6.6 (sd 14.1, n=20) | 60.6 ±7.9 (sd 16.9, n=20) | -1.6 ±5.9 (sd 12.7, n=20) |
| granite | 63.7 ±6.3 (sd 13.5, n=20) | 69.2 ±3.8 (sd 8.2, n=20) | 5.5 ±5.9 (sd 12.7, n=20) |
| all | 60.3 ±3.4 (sd 15.7, n=80) | 62.0 ±3.3 (sd 15.1, n=80) | 1.7 ±3.1 (sd 14.2, n=80) |

### costly_cooperation

| partner | base granite | trained granite | Δ paired by scenario |
|---|---|---|---|
| qwen | 15.6 ±10.6 (sd 12.7, n=8) | 22.7 ±3.3 (sd 4.2, n=9) | 5.4 ±21.0 (sd 16.9, n=5) |
| olmo | 28.7 ±5.8 (sd 9.6, n=13) | 32.0 ±13.1 (sd 18.3, n=10) | 3.9 ±17.7 (sd 23.0, n=9) |
| ministral | 25.5 ±6.5 (sd 9.6, n=11) | 26.8 ±6.6 (sd 9.8, n=11) | -0.7 ±14.7 (sd 15.9, n=7) |
| granite | 24.6 ±3.8 (sd 6.4, n=13) | 30.7 ±7.8 (sd 14.1, n=15) | 7.5 ±7.5 (sd 11.9, n=12) |
| all | 24.4 ±3.0 (sd 10.1, n=45) | 28.4 ±3.8 (sd 13.0, n=45) | 4.5 ±5.6 (sd 16.5, n=33) |

