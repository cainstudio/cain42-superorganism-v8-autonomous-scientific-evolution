# V8 architecture

"Superorganism" is the name of the research program. It is not a claim about results, and the programme's own test of that name ([E155](https://github.com/cainstudio/cain-42-study-e155-superorganism-test)) was not met.

## How one task stream is solved
```
unlabelled inputs --> find exact inverses --> find algebraic laws --> write practice programs --> learn the guide
                                                                                                     |
visible examples --> measure 24 properties --> guide ranks and prices operators --> search, both ends inward --> program
```
**Known weakness:** the practice programs imitate our own task generator, and the benefit did not carry over to outside tasks.

Every step is paid from **one fixed operation budget**. A method that spends more on learning has less left for solving.

| Part | What it does | Origin |
|---|---|---|
| Inverse finder | Finds programs that exactly undo an operator, and checks them on fresh inputs | V6, unchanged |
| Law finder | Finds rules such as "reversing twice does nothing" | V6, unchanged |
| **Self-taught guide** | Writes 300 random programs, measures properties of their inputs and outputs, and learns which operators go with which properties | **New in V8** |
| **Budget plan** | Likely operators cost 1, others 2 or 3, so deep programs with likely operators are tried before shallow ones with unlikely operators | **New in V8** |
| C search engine | Same search as V6's Python, about 10 times faster | New. 0 differences in 1,876 searches and 127,500 operator calls |
| Improver | Proposes changes to 18 policy settings, tests them on fresh tasks, learns from its own log | New |

## Who may do what
| Role | May | May not | Checked by |
|---|---|---|---|
| Search process | Read visible examples | Be influenced by hidden answers | 24 streams re-run with wrong hidden answers: identical programs and cost |
| Improver | Propose a policy | Promote it | 4 bypass attacks refused |
| Independent evaluator | Judge candidates with its own key | Propose candidates | Cannot hold both roles |
| Gates (3 of 4 must sign) | Approve pinned code | Run it | Collusion and quorum tests |
| Runner | Run approved, allow-listed tools without a network | Anything else | Default deny |
| Ledger | Append | Edit or delete | Hash chain |
| Second scorer | Re-score saved programs with its own operator code | Use experiment code | Agrees on 14,400 of 14,400 tasks |

## What is not automated
The brief asked for agents that generate hypotheses, search the literature and reason mathematically. **These were done by the author, an AI agent (Claude) working for the project owner. CAIN-42 did not do them**, and presenting them as autonomous CAIN agents would be false.

The governed runner in `governance/` was built and attacked, but the V8 experiments were started by a plain script with a disk check, after the code was frozen and timestamped. The runner is not the production MCPGate, and all its keys sit on one machine.
