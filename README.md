# CAIN-42 Superorganism V8: a search that teaches itself where to look

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external scientific replications: 0

**Release 1, 15 December 2026.** Two of four experiments are complete. The recursion study and the test on outside tasks were still running when this was published, and their results will be added whichever way they go.

## Results
| Experiment | Question | Result |
|---|---|---|
| **GUIDE-8** (complete) | Does a guide learned from self-made practice programs help, when all learning is paid from the same budget? | **Yes, on our own synthetic tasks.** 4 of 4 preregistered tests supported |
| **CHAMPION-8** (complete) | Does one long run of self-improvement beat its starting point? | **Not supported.** +0.009 [−0.001, +0.018], p = 0.10 |
| **RECUR-8** (running) | Does improving the improver help, and does it repeat? | No result yet ([raw rows so far](progress/README.md)) |
| **EXTERNAL-8** (not started) | Does the guide help on tasks written outside the project? | No result yet |

### GUIDE-8: 120 task streams, 3 domains, 12 arms, 34,560 evaluations
| GUIDED compared with | Difference in solve rate | 95% interval | Preregistered bar | Verdict |
|---|---|---|---|---|
| Handwritten inverses, same policy (strongest handwritten baseline) | +0.042 | 0.030 to 0.055 | 0.03 | Supported |
| V6's G2 | +0.088 | 0.074 to 0.101 | 0.05 | Supported |
| The same guide with its knowledge shuffled | +0.073 | 0.060 to 0.087 | 0.03 | Supported |
| The same policy without a guide | +0.061 | 0.048 to 0.074 | 0.03 | Supported |

All four have Holm-corrected p < 0.0001. A [second statistics program](checks/second_stats.py), written separately with a different method, gives the same numbers. Solve rate: GUIDED 0.740, handwritten 0.698, V6's G2 0.652, plain search 0.243. Every arm had the same budget of 5,400 operations per task. GUIDED gave 108 wrong answers against 98 for the handwritten baseline, out of 2,880 tasks each.

## Why to be careful
- **The practice programs have the same shape as our test tasks.** That may inflate the benefit. EXTERNAL-8 is the check, and it has not run yet.
- The author (an AI agent, Claude, working for the project owner) designed the method. The system learned *which operators go with which properties*. It did not invent the idea.
- The method is not new. [BUSTLE](https://arxiv.org/abs/2007.14381) is very close. No Tier 3 or Tier 4 novelty is claimed.
- This is internal, preregistered development evidence, not confirmatory. Nobody outside the project has checked it.

## Related
[Earlier frozen study, ASCENT-1](https://github.com/cainstudio/cain42-ascent-1-frozen-study) · [Fast engine](https://github.com/cainstudio/cain42-fast-synthesis-engine) · [Governance attack suite](https://github.com/cainstudio/cain42-governance-attack-suite) · [Exact statistics](https://github.com/cainstudio/cain42-exact-statistics)

## Contents
[Preregistration](v8/PREREGISTRATION.md) · [Results](results/results8_part1.json) · [Limits and failures](LIMITATIONS.md) · [Gates A to H](GATES.json) · [Architecture](ARCHITECTURE.md) · [Novelty registry](NOVELTY_REGISTRY.json) · [Governance tests](governance/governance_results.json) · [Resources](RESOURCE_REPORT.md) · [Replication guide](external_replication/REPLICATION_GUIDE.md) · [Audit of V6 and V7](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15)

## Check it
Needs Python 3.10 or newer, nothing else.
```
python3 -I verify.py
python3 -I tamper_test.py
```
The code and analysis were frozen before the runs. The hash list has an [outside timestamp](v8/FROZEN.sha256.tsr) (Sectigo, 19:08:23 UTC).
