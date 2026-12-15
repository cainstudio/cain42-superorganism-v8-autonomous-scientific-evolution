# Limits, failures and open questions

## Did not work
- **Transfer to outside tasks:** −0.008 on OEIS and +0.016, unreliable, on Hacker's Delight.
- **Recursive improvement:** learned improvers did no better than unlearned ones, over 24 lineages.
- **Long self-improvement run:** 240 trials gave +0.009, not significant. It gained on strings (+0.030) and not on bytes (−0.008) or graphs (+0.004).
- **Learning from its own solved tasks while working:** +0.001, no effect.
- **Learned inverses against handwritten ones:** with the same policy and no guide, the learned ones are 0.019 worse. They cost operations to find.
- **Guide without per-task properties:** solve rate falls to 0.439. General preferences alone do harm.

## Limits
- Three small synthetic domains with a shared style of task generator. The outside tasks show that the gain does not generalise.
- The graph domain was used in development pilots of the guide, so it is not unseen for GUIDE-8.
- The guide depends on exact inverses. Without them the solve rate is 0.321.
- A pipeline check ran the Hacker's Delight tasks twice before the freeze. This is also stated in the preregistration.
- The experiments were started by a plain script (`development/launch8.sh`, which contains a private folder path), not by the governed runner in `governance/`.
- `governance/` tests a research runner with all keys on one machine. It says nothing about the production MCPGate.
- The second scorer and the audit code were written by the same author as the experiment. They are separate code, not independent people.

## V7's plateau: what we know so far
| Possible explanation | Evidence so far |
|---|---|
| The search lacked information about each task | Supported: adding the guide gave +0.061 over the same policy |
| The wrong baseline hid the problem | Supported: handwritten inverses were given less compute in V6 and V7 ([audit](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15)) |
| Noisy promotion decisions | Suspected. A check is queued |
| Too little composition | Not supported: V7's macros changed the solve rate by −0.002 to −0.005, not significant |
| Proposals that do not learn | Not supported: learned proposals did no better (R1, −0.002) |
| Weak inheritance | Not supported: keeping the inherited policy added +0.010, not significant |
| Overfitting to our task generator | Supported for the guide: its gain disappears on outside tasks |
