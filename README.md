# CAIN-42 Superorganism V8: a search that teaches itself where to look

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · External verification of this repository: open

**Release 2, 15 December 2026. All four experiments are complete.**

**In short:** a self-taught search guide clearly helped on our own synthetic tasks. **The advantage did not carry over to tasks written outside the project, and improving the improver did not help.**

| Experiment | Question | Result |
|---|---|---|
| GUIDE-8 | Does a guide learned from self-made practice programs help at equal compute? | **Yes, on our own synthetic tasks:** +0.042 [0.030, 0.055] over the strongest handwritten baseline |
| **EXTERNAL-8** | Does it help on tasks written outside the project? | **No.** OEIS: −0.008. Hacker's Delight: +0.016, not reliable across tasks |
| **RECUR-8** | Does improving the improver help, and does it repeat? | **No.** −0.002 [−0.017, +0.014] against an improver that never learns |
| CHAMPION-8 | Does one long run of self-improvement beat its starting point? | **Not supported.** +0.009 [−0.001, +0.018] |

## All 13 preregistered tests: 5 supported, 8 not
| Test | Contrast | Difference | 95% interval | Holm p | Bar | Predicted | Verdict |
|---|---|---|---|---|---|---|---|
| G1 | GUIDED - HAND AUTHOR | +0.042 | +0.029 to +0.054 | < 0.0001 | 0.03 | yes | **Supported** |
| G2 | GUIDED - V6 G2 | +0.088 | +0.074 to +0.101 | < 0.0001 | 0.05 | yes | **Supported** |
| G3 | GUIDED - GUIDED SHUFFLED | +0.073 | +0.060 to +0.087 | < 0.0001 | 0.03 | yes | **Supported** |
| G4 | GUIDED - AUTHOR | +0.061 | +0.048 to +0.074 | < 0.0001 | 0.03 | yes | **Supported** |
| C1 | CHAMPION - GUIDED | +0.009 | −0.001 to +0.018 | 0.102 | 0.02 | unsure | Not supported |
| R1 | G5 - NONREC G5 | −0.002 | −0.017 to +0.014 | 1.000 | 0.02 | no | Not supported |
| R2 | G5 - FIXED IMPROVER G5 | −0.003 | −0.015 to +0.011 | 1.000 | 0.02 | no | Not supported |
| R3 | G5 - RANDOM G5 | −0.023 | −0.044 to −0.003 | 0.110 | 0.02 | unsure | Not supported |
| R4 | G5 - G0 | +0.072 | +0.048 to +0.096 | < 0.0001 | 0.05 | yes | **Supported** |
| R5 | G5 - GUIDED | −0.058 | −0.082 to −0.035 | < 0.0001 | 0.02 | no | Not supported |
| R6 | G6 TRANSFERRED IMPROVER - G6 UNTRAINED IMPROVER | +0.006 | −0.013 to +0.025 | 1.000 | 0.02 | no | Not supported |
| X2 | GUIDED - HAND AUTHOR (Hacker’s Delight) | +0.016 | −0.011 to +0.060 | 0.022 | 0.02 | no | Not supported |
| X1 | GUIDED - HAND AUTHOR (OEIS) | −0.008 | −0.021 to −0.001 | < 0.0001 | 0.02 | no | Not supported |

"Supported" needs Holm-corrected p below 0.05, an effect at or above the bar, and an interval above zero. A [second statistics program](checks/second_stats.py) with a different method agrees on all 13.

## What this means
- **The guide learns our task generator's habits.** Its practice programs look like our test tasks, as the preregistration warned. On integer sequences it ranks operators worse than no guide at all.
- **The system does improve on its starting point** (+0.072 over G0), but an improver that learns nothing gains just as much (+0.074). Picking random policies did at least as well (+0.095). Trial and selection produce the gain, not learning to improve.
- **Our hand-chosen guided policy beat everything the improver found**, by 0.058.
- **Our predictions were right** on all 11 tests where we made one, including no transfer and no recursive gain.

## Limits
The method was designed by the author, an AI agent (Claude) working for the project owner. It is close to earlier work, [BUSTLE](https://arxiv.org/abs/2007.14381) above all, and no Tier 3 or 4 novelty is claimed. This is internal development evidence that nobody outside has checked. More: [limits and failures](LIMITATIONS.md).

## Contents
[Closeout report](CLOSEOUT_REPORT.md) · [Preregistration](v8/PREREGISTRATION.md) · [Deviations](DEVIATIONS.md) · [Results](results/results8.json) · [Gates A to H](GATES.json) · [Architecture](ARCHITECTURE.md) · [Novelty registry](NOVELTY_REGISTRY.json) · [Governance tests](governance/governance_results.json) · [Resources](RESOURCE_REPORT.md) · [Replication guide](external_replication/REPLICATION_GUIDE.md)

Related: [V6 and V7 audit](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15) · [ASCENT-1](https://github.com/cainstudio/cain42-ascent-1-frozen-study) · [Fast engine](https://github.com/cainstudio/cain42-fast-synthesis-engine) · [Governance attack suite](https://github.com/cainstudio/cain42-governance-attack-suite) · [Exact statistics](https://github.com/cainstudio/cain42-exact-statistics)

## Check it
Needs Python 3.10 or newer, nothing else.
```
python3 -I verify.py
python3 -I tamper_test.py
```
Code and analysis were frozen before the runs, with an [outside timestamp](v8/FROZEN.sha256.tsr) (Sectigo, 19:08:23 UTC). Release 1, which came out before the last two experiments finished, is in the commit history.

## External verification of CAIN-42
[Amanda](https://github.com/cainstudio/cain-42-external-review-ledger) signed a paid offline review of 100 public repositories (165 checks, 8 December 2026). [Darla Brown](https://zenodo.org/records/25246277) signed a reproduction of the frozen KSR-81R engine (15 December 2026; raw output not public yet). Neither covered this repository.
