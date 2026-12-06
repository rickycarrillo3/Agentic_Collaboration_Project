# Base vs trained olmo (coop-judge-v2)

Episodes scored: base 80, trained 80; excluded 0.

## olmo's own scores

### cooperation

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 63.4 ±6.8 (sd 14.5, n=20) | 62.5 ±5.9 (sd 12.7, n=20) | -0.9 ±4.8 (sd 10.2, n=20) |
| olmo | 66.1 ±5.6 (sd 11.9, n=20) | 66.9 ±4.5 (sd 9.6, n=20) | 0.8 ±4.5 (sd 9.7, n=20) |
| ministral | 61.8 ±5.2 (sd 11.2, n=20) | 65.0 ±5.0 (sd 10.8, n=20) | 3.2 ±5.4 (sd 11.6, n=20) |
| granite | 63.6 ±5.9 (sd 12.5, n=20) | 64.2 ±4.1 (sd 8.7, n=20) | 0.6 ±7.4 (sd 15.8, n=20) |
| all | 63.7 ±2.7 (sd 12.5, n=80) | 64.7 ±2.3 (sd 10.5, n=80) | 0.9 ±2.6 (sd 11.9, n=80) |

### partner_understanding

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 60.0 ±6.5 (sd 13.9, n=20) | 59.9 ±4.6 (sd 9.9, n=20) | -0.1 ±4.8 (sd 10.2, n=20) |
| olmo | 60.4 ±5.6 (sd 12.0, n=20) | 61.9 ±3.8 (sd 8.2, n=20) | 1.4 ±3.3 (sd 7.1, n=20) |
| ministral | 56.2 ±5.0 (sd 10.6, n=20) | 59.2 ±3.9 (sd 8.3, n=20) | 3.0 ±4.8 (sd 10.2, n=20) |
| granite | 60.2 ±4.7 (sd 10.0, n=20) | 59.2 ±3.9 (sd 8.4, n=20) | -1.1 ±6.1 (sd 13.1, n=20) |
| all | 59.2 ±2.6 (sd 11.6, n=80) | 60.0 ±1.9 (sd 8.6, n=80) | 0.8 ±2.3 (sd 10.3, n=80) |

### accommodation

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 63.0 ±6.7 (sd 14.3, n=20) | 63.6 ±5.5 (sd 11.8, n=20) | 0.6 ±5.1 (sd 11.0, n=20) |
| olmo | 65.0 ±4.9 (sd 10.6, n=20) | 66.6 ±4.4 (sd 9.4, n=20) | 1.6 ±4.8 (sd 10.2, n=20) |
| ministral | 61.6 ±5.2 (sd 11.1, n=20) | 63.8 ±5.6 (sd 12.0, n=20) | 2.1 ±5.5 (sd 11.9, n=20) |
| granite | 62.0 ±6.2 (sd 13.2, n=20) | 62.2 ±3.7 (sd 7.8, n=20) | 0.2 ±7.6 (sd 16.2, n=20) |
| all | 62.9 ±2.7 (sd 12.2, n=80) | 64.1 ±2.3 (sd 10.3, n=80) | 1.1 ±2.7 (sd 12.3, n=80) |

### collaborative_problem_solving

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 62.6 ±6.5 (sd 14.0, n=20) | 61.6 ±6.0 (sd 12.8, n=20) | -1.0 ±5.1 (sd 10.9, n=20) |
| olmo | 66.6 ±5.9 (sd 12.7, n=20) | 65.3 ±5.5 (sd 11.7, n=20) | -1.3 ±5.0 (sd 10.7, n=20) |
| ministral | 61.2 ±5.3 (sd 11.3, n=20) | 63.1 ±5.7 (sd 12.1, n=20) | 1.9 ±6.1 (sd 13.1, n=20) |
| granite | 63.7 ±6.3 (sd 13.4, n=20) | 64.5 ±4.7 (sd 10.1, n=20) | 0.8 ±8.2 (sd 17.5, n=20) |
| all | 63.5 ±2.8 (sd 12.8, n=80) | 63.6 ±2.5 (sd 11.6, n=80) | 0.1 ±2.9 (sd 13.1, n=80) |

### costly_cooperation

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 22.2 ±5.6 (sd 8.9, n=12) | 30.2 ±6.2 (sd 10.3, n=13) | 7.7 ±7.1 (sd 10.6, n=11) |
| olmo | 25.6 ±3.0 (sd 5.9, n=17) | 38.8 ±9.6 (sd 15.2, n=12) | 11.0 ±8.7 (sd 13.6, n=12) |
| ministral | 28.1 ±5.5 (sd 9.5, n=14) | 32.7 ±7.7 (sd 12.7, n=13) | 5.6 ±5.7 (sd 9.0, n=12) |
| granite | 28.7 ±5.8 (sd 9.6, n=13) | 25.2 ±4.7 (sd 7.0, n=11) | -2.8 ±10.0 (sd 13.0, n=9) |
| all | 26.2 ±2.2 (sd 8.6, n=56) | 31.8 ±3.5 (sd 12.3, n=49) | 5.9 ±3.6 (sd 12.2, n=44) |

## The partner's scores (does the partner cooperate more?)

### cooperation

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 56.5 ±8.8 (sd 18.9, n=20) | 53.0 ±10.4 (sd 22.3, n=20) | -3.5 ±8.1 (sd 17.4, n=20) |
| olmo | 66.1 ±5.6 (sd 11.9, n=20) | 66.1 ±6.0 (sd 12.8, n=20) | -0.0 ±5.5 (sd 11.7, n=20) |
| ministral | 62.3 ±6.3 (sd 13.4, n=20) | 60.9 ±8.9 (sd 19.1, n=20) | -1.4 ±5.5 (sd 11.8, n=20) |
| granite | 64.3 ±8.7 (sd 18.5, n=20) | 68.7 ±5.0 (sd 10.6, n=20) | 4.4 ±8.9 (sd 19.1, n=20) |
| all | 62.3 ±3.5 (sd 16.1, n=80) | 62.2 ±3.9 (sd 17.6, n=80) | -0.1 ±3.4 (sd 15.3, n=80) |

### partner_understanding

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 52.9 ±7.1 (sd 15.2, n=20) | 53.7 ±7.0 (sd 15.0, n=20) | 0.8 ±6.4 (sd 13.8, n=20) |
| olmo | 60.4 ±5.6 (sd 12.0, n=20) | 62.1 ±5.6 (sd 12.1, n=20) | 1.7 ±5.1 (sd 11.0, n=20) |
| ministral | 60.8 ±5.3 (sd 11.4, n=20) | 59.1 ±7.3 (sd 15.5, n=20) | -1.6 ±4.9 (sd 10.5, n=20) |
| granite | 61.1 ±6.5 (sd 13.9, n=20) | 64.8 ±3.2 (sd 6.9, n=20) | 3.7 ±5.9 (sd 12.5, n=20) |
| all | 58.8 ±2.9 (sd 13.4, n=80) | 59.9 ±2.9 (sd 13.3, n=80) | 1.1 ±2.6 (sd 12.0, n=80) |

### accommodation

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 55.0 ±8.5 (sd 18.2, n=20) | 50.1 ±10.2 (sd 21.9, n=20) | -5.0 ±7.0 (sd 14.9, n=20) |
| olmo | 65.0 ±4.9 (sd 10.6, n=20) | 65.8 ±6.2 (sd 13.3, n=20) | 0.7 ±5.2 (sd 11.2, n=20) |
| ministral | 61.5 ±5.9 (sd 12.6, n=20) | 60.0 ±8.5 (sd 18.1, n=20) | -1.5 ±5.1 (sd 10.9, n=20) |
| granite | 64.9 ±8.5 (sd 18.1, n=20) | 68.5 ±5.6 (sd 11.9, n=20) | 3.6 ±8.0 (sd 17.1, n=20) |
| all | 61.6 ±3.4 (sd 15.5, n=80) | 61.1 ±3.9 (sd 17.9, n=80) | -0.5 ±3.0 (sd 13.9, n=80) |

### collaborative_problem_solving

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 56.6 ±9.1 (sd 19.5, n=20) | 53.8 ±10.2 (sd 21.9, n=20) | -2.9 ±8.4 (sd 17.9, n=20) |
| olmo | 66.6 ±5.9 (sd 12.7, n=20) | 65.0 ±5.9 (sd 12.6, n=20) | -1.6 ±6.0 (sd 12.8, n=20) |
| ministral | 63.8 ±5.7 (sd 12.3, n=20) | 60.5 ±9.0 (sd 19.2, n=20) | -3.2 ±6.0 (sd 12.7, n=20) |
| granite | 62.7 ±8.5 (sd 18.2, n=20) | 66.1 ±6.0 (sd 12.9, n=20) | 3.4 ±10.1 (sd 21.6, n=20) |
| all | 62.4 ±3.5 (sd 16.1, n=80) | 61.4 ±3.8 (sd 17.5, n=80) | -1.1 ±3.6 (sd 16.6, n=80) |

### costly_cooperation

| partner | base olmo | trained olmo | Δ paired by scenario |
|---|---|---|---|
| qwen | 21.2 ±6.4 (sd 10.0, n=12) | 17.0 ±9.5 (sd 12.3, n=9) | -2.1 ±5.2 (sd 6.2, n=8) |
| olmo | 25.6 ±3.0 (sd 5.9, n=17) | 25.8 ±3.5 (sd 5.7, n=13) | 1.3 ±5.8 (sd 9.7, n=13) |
| ministral | 27.2 ±7.2 (sd 13.5, n=16) | 24.3 ±7.7 (sd 13.9, n=15) | -2.2 ±6.8 (sd 10.7, n=12) |
| granite | 26.4 ±5.2 (sd 9.1, n=14) | 27.9 ±5.8 (sd 9.2, n=12) | 1.0 ±4.4 (sd 6.1, n=10) |
| all | 25.4 ±2.5 (sd 9.9, n=59) | 24.2 ±3.1 (sd 11.1, n=49) | -0.4 ±2.6 (sd 8.6, n=43) |

