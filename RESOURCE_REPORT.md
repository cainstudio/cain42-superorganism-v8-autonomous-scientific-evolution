# Resources

Machine: 2 virtual CPUs, 3.3 GB memory, no GPU. The launch script refuses to start a stage with less than 12 GB of free disk. No paid service was used.

| Stage | Evaluations | Time on the clock (machine shared with other work) |
|---|---|---|
| GUIDE-8 | 34,560 | 3 minutes |
| CHAMPION-8 | 240 trials, then 8,640 | 4 minutes |
| RECUR-8 | 24 lineages | 60 minutes (1.1 CPU-hours, 38 MB peak memory per worker) |
| EXTERNAL-8 | 624 runs | 2 to 3 minutes |

| Arm | Operations used per task (budget 5,400) | Solve rate |
|---|---|---|
| Plain search | 4,983 | 0.243 |
| V6's G2 | 3,674 | 0.652 |
| Handwritten inverses, same policy | 4,368 | 0.698 |
| **GUIDED** | 4,076 | 0.740 |

GUIDED used 7% fewer operations than the handwritten baseline.
