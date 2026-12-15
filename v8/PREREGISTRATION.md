# V8 preregistration (development evidence)

Written 15 December 2026, before any of the runs below. Status: AGI NOT ESTABLISHED, RSI EXPERIMENTAL, LEVEL E NOT ESTABLISHED, independent external replications 0. This is an internal, frozen development study. It has had no outside review and is **not confirmatory**. No SyGuS or SRBench data is used.

Common rules: each arm gets 5,400 operations per task, and **everything** is charged to that budget: probing, laws, inverse search, validation, practice programs, properties and solving. A "solved" task means correct on hidden examples. Tests are two-sided exact sign-flip tests on integer counts, with Holm correction inside each experiment. SUPPORTED needs three things: Holm p < 0.05, an effect at or above the bar, and a 95% interval above zero.

## 1. GUIDE-8: does the self-taught guide help?
The organism samples 300 random programs of its own, measures simple input/output properties, and learns which operators go with which properties. It then orders and prices operators per task. 40 new streams of 24 tasks in each of 3 domains (seeds 710001 to 710040), 12 arms.

| Test | Contrast | Bar | Prediction |
|---|---|---|---|
| G1 | GUIDED − handwritten inverses with the same policy | 0.03 | yes |
| G2 | GUIDED − V6's G2 | 0.05 | yes |
| G3 | GUIDED − same guide with its knowledge shuffled between operators | 0.03 | yes |
| G4 | GUIDED − same policy without guide | 0.03 | yes |

## 2. RECUR-8: does improving the improver help, and does it repeat?
24 lineages (seeds 101 to 124). 24 paired evaluations per generation, the same number for every compared arm. G3 edits the search policy at random. G4 learns from G3's log which edits to propose. G5 chooses its own learning settings from G4's log. G6 takes the learned improver to the graph domain, which no earlier generation used.

| Test | Contrast | Bar | Prediction |
|---|---|---|---|
| R1 | G5 − same evaluations with an improver that never learns | 0.02 | no |
| R2 | G5 − G4's improver kept fixed | 0.02 | no |
| R3 | G5 − random policies | 0.02 | unsure |
| R4 | G5 − G0 | 0.05 | yes |
| R5 | G5 − the hand-chosen guided policy | 0.02 | no |
| R6 | G6 transferred improver − untrained improver, graph domain | 0.02 | no |

Recursive improvement counts as supported only if R1 **and** R2 pass. Valid only if total search operations of G5, NONREC_G5, FIXED_IMPROVER_G5 and RANDOM_G5 differ by at most 15%.

## 3. CHAMPION-8: one long run
6 rounds of 40 evaluations starting from the guided policy, then 40 fresh streams per domain (seeds 720001 to 720040). C1: CHAMPION − GUIDED, bar 0.02. Prediction: unsure.

## 4. EXTERNAL-8: tasks written outside this project
Hacker's Delight (23 tasks) and OEIS "core" sequences, chosen by the rules in `external.py`. One run per lineage seed. X1 (OEIS) and X2 (Hacker's Delight): GUIDED − handwritten inverses with the same policy, bar 0.02. The interval resamples **tasks**, because the runs share them. Prediction: no. The practice programs resemble our own test generator, and many outside tasks need programs longer than this search can reach.

## Known weaknesses, stated in advance
- The guide's properties, the learning rule, the list of policy settings and the practice-program sampler were written by the author (an AI agent, Claude, working for the project owner). The organism learns *what goes with what*; it did not invent the method.
- The practice programs have the same chain shape as our test generator. GUIDE-8 can therefore overstate the benefit. EXTERNAL-8 is the check.
- The graph domain was run in development pilots of the guide (12 streams), so it is unseen for G3 to G5 but not for the guide's design.
- A pipeline check ran the Hacker's Delight tasks twice before this freeze, and we saw one number for X2 (+0.02). No OEIS term was read before the freeze.
- The operators for integers and 32-bit words were chosen by the author before any outside task was run.
- Prior art: DeepCoder ([Balog et al. 2017](https://arxiv.org/abs/1611.01989)), property signatures ([Odena and Sutton 2020](https://arxiv.org/abs/2002.09030)), DreamCoder ([Ellis et al. 2021](https://arxiv.org/abs/2006.08381)). No claim of global novelty.
