# What is implemented, what is tested, what is only claimed

Based on public repositories. The main CAIN-42 engine source is not public, so "source public" refers to the code shipped with each experiment.

**Labels.** *Tested, supported*: controlled internal evidence. *Tested, not supported*: a controlled test failed or was null. *Partial*: mixed results or a weak control. *Design claim*: described, with no public code or measurement.

| Capability | Source public? | Label | Best evidence | What weakens it |
|---|---|---|---|---|
| First-order improvement (search finds better mechanisms) | Yes | Tested, supported | Stream V2: +0.150 over human design at 0.67x compute | Small constructed task language |
| Exact-inverse invention | Yes | Tested, supported | DISCOP-2: +0.096 over plain search | Level with 8 hand-written inverses in DISCOP-2; the method is known from earlier literature |
| Invention beyond the supplied vocabulary | Yes | Tested, not supported | HO-16: without the hand-written bundle, discovery fell to 0.418 of its level | [All-options-on check](https://github.com/cainstudio/cain42-agi-rsi-superorganism-evidence-2026-12-14/blob/main/corrections-2026-12-15/all-options-on/README.md): supplied options simply switched on beat the recursive arm in 8 of 9 studies |
| One step of improving the improver | Yes | Partial | RSI-SO-2 +0.040; IGNITION-1 v2 +0.217 from a weak start | KSR-143R: +0.043, below its 0.05 bar |
| Compounding over generations | Yes | Tested, not supported | LINEAGE-1/2/3, IGNITION-1 v2 | V4 and V5 report compounding, but without the all-options-on control |
| Inheritance between generations | Yes | Partial | RSI-SO-2 H6 +0.160 | LINEAGE-2: starting from the human default did as well |
| Transfer to unfamiliar domains | Yes | Partial | Automata 0.869 vs 0.750 | XFER-1 and V8-GATE-K negative; V4 lost to a human heuristic on unseen domains |
| Collective beats the individual | Yes | Tested, not supported | E155: 0 candidates accepted, 0 exchanges | Never shown |
| Memory pruning | Yes | Partial | V5: 2,276 vs 2,478 ops at the same score | One stress test |
| Failure (plateau) prediction | Yes | Tested, not supported | V5: accuracy 0.399, recall 0.287 | |
| Governed shared memory, quorum rules | Verifiers and records only | Partial | 344 sealed bundles | Record-level checks; engine source withheld |
| Action authorisation (CAIN, MCPGate) | No | Partial | EXTBENCH-RSI-1: 941 receipts | No outside security review |
| Cryptographic evidence | Yes | Tested, supported | Our census re-hashed the public manifests ([results](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15/blob/main/census/V6_GITHUB_RESEARCH_CENSUS.md)) | Shows files are unaltered, not that conclusions are right |
| Autonomous research planning and hypothesis generation | Partly | Design claim | Mission reports | No measurement against a baseline found |
| Independent external replication | n/a | 0 | | One signed run claim is [incomplete](https://github.com/cainstudio/cain42-superorganism-v6-v7-audit-2026-12-15/blob/main/verification/DARLA_BROWN_EXTERNAL_VERIFICATION_RECORD.md) |
