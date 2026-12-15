# V8 closeout report

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · Independent external scientific replications: 0

**What CAIN invented.** Nothing new in principle. It found exact inverses for operators, almost all of which are a single supplied operator. The guide method was designed by the author.

**What it learned.** Which operators go with which input and output properties, from 300 programs it wrote itself. Shuffling that knowledge removes the gain (+0.073 difference).

**What it improved.** Solve rate on our synthetic tasks: 0.652 for V6's G2, 0.698 for the strongest handwritten baseline, 0.740 for the guide, at equal operation budgets. The self-improving system also improved on its own starting point (+0.072).

**What transferred.** Within our synthetic tasks, the guide helped in all three domains. It did **not** transfer to outside tasks. The learned improver did not transfer to a new domain either (R6, +0.006).

**What failed.**
- Recursive improvement: an improver that learns is no better than one that does not (R1, −0.002), and tuning its own learning settings adds nothing (R2, −0.003).
- The long self-improvement run (+0.009, not significant).
- Outside tasks: at most 31% of Hacker's Delight and 13% of OEIS solved by any method. Plain search beat the guide on Hacker's Delight (0.304 against 0.277).
- On OEIS the guide returned 65 wrong programs per 152 tasks, against 57 for the handwritten baseline. Programs that fit six terms are often wrong about the next six.

**Which improvements were causal.** The guide's, on synthetic tasks: shuffled, order-only and removed versions all score lower. For G0 to G5 the cause is trial and selection, not learned improvement, because unlearned and random proposals gain as much.

**Which recursive levels were supported.**
| Step | Change | Reading |
|---|---|---|
| G0 to G3 | +0.037 | Supported by a secondary test: choosing better search settings helps |
| G3 to G4 | +0.029 | Real gain, but an improver that never learns did as well (difference +0.006, p = 0.39). Not second-order improvement |
| G4 to G5 | +0.007 | Not significant |
| G6 | +0.006 | Not supported |

**What is unproven.** That any learned guide helps on tasks outside our generator; any recursive improvement; compounding; autonomous research.

**What outsiders must reproduce.** The GUIDE-8 gain, first with their own seeds and then on their own tasks, where we now expect it to fail. [Guide](external_replication/REPLICATION_GUIDE.md).

**What the next stage needs.** Practice programs that do not copy our test generator, promotion decisions based on more tasks, and outside tasks used as the main test. It fits on the present machine (2 CPUs, under 50 MB per worker). More processors would make it faster.

Overall qualification: **NOT ACHIEVED.** See [GATES.json](GATES.json).
