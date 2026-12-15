# How to replicate V8

Independent external replications so far: **0**. A result that disagrees with ours is as useful as one that agrees.

## What counts as what
| Kind | What you do | What it shows |
|---|---|---|
| Package check | Run `verify.py` | Files are unaltered and the statistics follow from the rows |
| Frozen re-run | Run our code with our seeds | The rows are reproducible |
| Independent reproduction | Run our code with **your** seeds and tasks | The effect is not tied to our seeds |
| **Scientific replication** | Write your own version from the description, on your own tasks | The idea itself holds |

Only the last one counts as an independent scientific replication, and only when someone outside the project does it.

## Requirements
Linux on x86-64, `gcc`, Python 3.10 or newer. No packages, network or GPU. Peak memory is below 100 MB per worker. Timings are in the [resource report](../RESOURCE_REPORT.md).

## Steps
```
python3 -I verify.py                                             # package check
cd v8 && gcc -O2 -march=x86-64-v2 -shared -fPIC -o libengine8.so engine8.c
python3 test_parity.py                                           # C search against the Python original
python3 run_guide.py 710001 40 /tmp/guide8.jsonl                 # frozen re-run; must equal results/guide8.jsonl
python3 run_guide.py <your seed> 40 /tmp/mine.jsonl              # your seeds
mkdir /tmp/mine && mv /tmp/mine.jsonl /tmp/mine/guide8.jsonl
python3 -I analyze8.py /tmp/mine /tmp/mine/out.json
```
Recursion study: `python3 run_recursion.py <first> <last> 1 24 out.jsonl`, with lineage numbers other than 1, 2 and 101 to 124.

If you recompile the library, its checksum will differ from the one in `FROZEN.sha256`. That is expected.

## The test that matters most
Use tasks that you wrote, in a domain you chose, with operators we have never seen. Compare GUIDED with **your** best handwritten inverses and policy at the same total operation budget. Our own outside-task test already failed to show a gain, so we expect no advantage there. A clear win would be the surprising result.

Suggested minimum: 3 new domains, 40 streams each, effect bar 0.03, Holm correction, all rows published.

## Please report
Commit, hardware, seeds, raw rows, every deviation, whether you have any connection to the project, and the result, whichever way it goes.
