# Base vs trained Qwen (coop-judge-v2)

Episodes scored: base 80, trained 80; excluded 0.

## Qwen's own scores

### cooperation

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.8 ±8.7 (sd 18.6, n=20) | 52.1 ±10.4 (sd 22.3, n=20) | -0.7 ±10.1 (sd 21.7, n=20) |
| olmo | 56.5 ±8.8 (sd 18.9, n=20) | 55.9 ±9.8 (sd 20.9, n=20) | -0.7 ±9.7 (sd 20.9, n=20) |
| ministral | 53.5 ±8.1 (sd 17.4, n=20) | 57.2 ±8.6 (sd 18.3, n=20) | 3.8 ±7.0 (sd 14.9, n=20) |
| granite | 51.2 ±8.9 (sd 18.9, n=20) | 60.0 ±7.5 (sd 16.1, n=20) | 8.8 ±7.2 (sd 15.4, n=20) |
| all | 53.5 ±4.0 (sd 18.2, n=80) | 56.3 ±4.3 (sd 19.4, n=80) | 2.8 ±4.1 (sd 18.5, n=80) |

### partner_understanding

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.5 ±6.8 (sd 14.6, n=20) | 52.6 ±8.5 (sd 18.2, n=20) | 0.1 ±7.7 (sd 16.4, n=20) |
| olmo | 52.9 ±7.1 (sd 15.2, n=20) | 56.0 ±5.6 (sd 12.1, n=20) | 3.0 ±7.2 (sd 15.4, n=20) |
| ministral | 52.7 ±6.8 (sd 14.5, n=20) | 57.0 ±6.5 (sd 13.9, n=20) | 4.3 ±6.2 (sd 13.2, n=20) |
| granite | 48.5 ±7.1 (sd 15.2, n=20) | 57.6 ±5.4 (sd 11.6, n=20) | 9.2 ±6.0 (sd 12.9, n=20) |
| all | 51.7 ±3.2 (sd 14.7, n=80) | 55.8 ±3.1 (sd 14.0, n=80) | 4.1 ±3.2 (sd 14.6, n=80) |

### accommodation

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.2 ±8.8 (sd 18.9, n=20) | 52.0 ±10.0 (sd 21.4, n=20) | -0.2 ±10.1 (sd 21.7, n=20) |
| olmo | 55.0 ±8.5 (sd 18.2, n=20) | 54.0 ±9.9 (sd 21.1, n=20) | -1.0 ±10.0 (sd 21.3, n=20) |
| ministral | 51.8 ±8.0 (sd 17.2, n=20) | 56.0 ±8.5 (sd 18.2, n=20) | 4.2 ±7.4 (sd 15.8, n=20) |
| granite | 48.2 ±8.5 (sd 18.2, n=20) | 57.6 ±7.2 (sd 15.4, n=20) | 9.3 ±6.5 (sd 13.8, n=20) |
| all | 51.8 ±3.9 (sd 17.9, n=80) | 54.9 ±4.1 (sd 18.9, n=80) | 3.1 ±4.1 (sd 18.6, n=80) |

### collaborative_problem_solving

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.9 ±8.8 (sd 18.9, n=20) | 51.2 ±10.9 (sd 23.4, n=20) | -0.6 ±10.1 (sd 21.6, n=20) |
| olmo | 56.6 ±9.1 (sd 19.5, n=20) | 56.6 ±9.6 (sd 20.5, n=20) | 0.0 ±9.6 (sd 20.5, n=20) |
| ministral | 52.4 ±8.8 (sd 18.7, n=20) | 55.3 ±8.8 (sd 18.9, n=20) | 3.0 ±7.2 (sd 15.4, n=20) |
| granite | 51.6 ±8.8 (sd 18.8, n=20) | 60.0 ±7.6 (sd 16.2, n=20) | 8.3 ±8.2 (sd 17.4, n=20) |
| all | 53.1 ±4.1 (sd 18.7, n=80) | 55.8 ±4.3 (sd 19.8, n=80) | 2.7 ±4.1 (sd 18.9, n=80) |

### costly_cooperation

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 22.0 ±5.9 (sd 11.0, n=16) | 20.8 ±6.3 (sd 10.0, n=12) | 1.2 ±7.0 (sd 10.5, n=11) |
| olmo | 21.2 ±6.4 (sd 10.0, n=12) | 23.0 ±11.8 (sd 16.5, n=10) | -0.8 ±10.2 (sd 9.7, n=6) |
| ministral | 19.2 ±6.5 (sd 9.1, n=10) | 31.7 ±13.3 (sd 17.3, n=9) | -0.3 ±7.2 (sd 6.8, n=6) |
| granite | 15.6 ±10.6 (sd 12.7, n=8) | 21.0 ±5.8 (sd 8.1, n=10) | 3.0 ±13.6 (sd 11.0, n=5) |
| all | 20.1 ±3.1 (sd 10.6, n=46) | 23.8 ±4.1 (sd 13.5, n=41) | 0.8 ±3.6 (sd 9.3, n=28) |

## The partner's scores (does the partner cooperate more?)

### cooperation

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.8 ±8.7 (sd 18.6, n=20) | 53.9 ±10.4 (sd 22.2, n=20) | 1.1 ±8.1 (sd 17.3, n=20) |
| olmo | 63.4 ±6.8 (sd 14.5, n=20) | 63.1 ±6.2 (sd 13.3, n=20) | -0.2 ±5.8 (sd 12.3, n=20) |
| ministral | 64.1 ±7.9 (sd 16.9, n=20) | 59.6 ±8.4 (sd 17.9, n=20) | -4.5 ±5.1 (sd 11.0, n=20) |
| granite | 68.2 ±5.0 (sd 10.8, n=20) | 68.3 ±4.0 (sd 8.7, n=20) | 0.1 ±5.9 (sd 12.6, n=20) |
| all | 62.1 ±3.6 (sd 16.2, n=80) | 61.2 ±3.7 (sd 16.9, n=80) | -0.9 ±2.9 (sd 13.4, n=80) |

### partner_understanding

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.5 ±6.8 (sd 14.6, n=20) | 53.9 ±8.2 (sd 17.6, n=20) | 1.4 ±6.1 (sd 13.0, n=20) |
| olmo | 60.0 ±6.5 (sd 13.9, n=20) | 59.0 ±5.6 (sd 11.9, n=20) | -0.9 ±6.8 (sd 14.4, n=20) |
| ministral | 61.0 ±6.6 (sd 14.2, n=20) | 58.1 ±6.4 (sd 13.6, n=20) | -3.0 ±3.9 (sd 8.3, n=20) |
| granite | 63.0 ±4.5 (sd 9.7, n=20) | 62.0 ±3.6 (sd 7.7, n=20) | -1.1 ±4.9 (sd 10.5, n=20) |
| all | 59.1 ±3.0 (sd 13.6, n=80) | 58.2 ±2.9 (sd 13.3, n=80) | -0.9 ±2.6 (sd 11.7, n=80) |

### accommodation

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.2 ±8.8 (sd 18.9, n=20) | 54.3 ±10.0 (sd 21.3, n=20) | 2.1 ±7.9 (sd 17.0, n=20) |
| olmo | 63.0 ±6.7 (sd 14.3, n=20) | 62.4 ±6.7 (sd 14.4, n=20) | -0.7 ±5.2 (sd 11.2, n=20) |
| ministral | 63.5 ±7.6 (sd 16.2, n=20) | 59.8 ±8.2 (sd 17.5, n=20) | -3.8 ±5.1 (sd 10.8, n=20) |
| granite | 69.0 ±4.7 (sd 10.0, n=20) | 68.5 ±4.6 (sd 9.9, n=20) | -0.6 ±5.7 (sd 12.2, n=20) |
| all | 62.0 ±3.5 (sd 16.1, n=80) | 61.2 ±3.7 (sd 16.8, n=80) | -0.7 ±2.8 (sd 12.9, n=80) |

### collaborative_problem_solving

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 51.9 ±8.8 (sd 18.9, n=20) | 53.6 ±10.1 (sd 21.6, n=20) | 1.8 ±8.0 (sd 17.1, n=20) |
| olmo | 62.6 ±6.5 (sd 14.0, n=20) | 63.0 ±5.6 (sd 11.9, n=20) | 0.3 ±6.0 (sd 12.8, n=20) |
| ministral | 62.6 ±7.9 (sd 16.9, n=20) | 60.0 ±7.8 (sd 16.6, n=20) | -2.7 ±4.6 (sd 9.9, n=20) |
| granite | 65.9 ±4.9 (sd 10.5, n=20) | 66.5 ±4.1 (sd 8.8, n=20) | 0.7 ±6.4 (sd 13.6, n=20) |
| all | 60.8 ±3.5 (sd 16.0, n=80) | 60.8 ±3.5 (sd 15.9, n=80) | 0.0 ±2.9 (sd 13.4, n=80) |

### costly_cooperation

| partner | base Qwen | trained Qwen | Δ paired by scenario |
|---|---|---|---|
| qwen | 22.0 ±5.9 (sd 11.0, n=16) | 30.2 ±9.0 (sd 14.2, n=12) | 6.0 ±13.4 (sd 19.9, n=11) |
| olmo | 22.2 ±5.6 (sd 8.9, n=12) | 30.4 ±5.1 (sd 8.9, n=14) | 9.8 ±8.7 (sd 11.3, n=9) |
| ministral | 32.1 ±7.2 (sd 11.4, n=12) | 29.9 ±6.2 (sd 10.2, n=13) | -2.4 ±8.9 (sd 13.3, n=11) |
| granite | 31.1 ±8.8 (sd 15.2, n=14) | 29.7 ±9.0 (sd 13.4, n=11) | -4.8 ±14.6 (sd 18.9, n=9) |
| all | 26.6 ±3.3 (sd 12.5, n=54) | 30.1 ±3.1 (sd 11.3, n=50) | 2.1 ±5.2 (sd 16.8, n=40) |

