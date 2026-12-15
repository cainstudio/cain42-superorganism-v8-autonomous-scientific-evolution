#!/bin/bash
# order: external data only after the freeze; one worker at a time
cd /root/cain-work/v7-evolution-20261215/v8 && sha256sum -c --quiet FROZEN.sha256 || exit 1
export PYTHONDONTWRITEBYTECODE=1; R=../runs; say(){ echo "$(date -u +%FT%TZ) $*"; }
ok(){ [ $(df --output=avail -BG / | tail -1 | tr -dc 0-9) -ge 12 ] || { say "STOP: disk below 12 GB"; exit 2; }; }
say start guide; ok; python3 run_guide.py 710001 40 $R/guide8.jsonl; say start champion; ok; python3 run_champion.py 6 40 $R/champion8.json; ok; python3 confirm_champion.py $R/champion8.json 720001 40 $R/champion8.jsonl
say start recursion; ok; python3 run_recursion.py 101 124 2 24 $R/recur8_a.jsonl & python3 run_recursion.py 102 124 2 24 $R/recur8_b.jsonl & wait; cat $R/recur8_a.jsonl $R/recur8_b.jsonl > $R/recur8.jsonl
say fetch external; python3 external.py fetch $R/oeis_core.json; say start external; ok; python3 external.py run $R/oeis_core.json $R/recur8.jsonl $R/champion8.json $R/external8.jsonl; sha256sum -c --quiet FROZEN.sha256 && say frozen files unchanged; python3 -I analyze8.py $R $R/results8.json; say done
