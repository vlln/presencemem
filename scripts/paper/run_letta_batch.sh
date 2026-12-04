#!/bin/bash
cd "$(dirname "$0")/.."
run_one() {
  local seed=$1
  if [ ! -f results/longitudinal/letta-seed$seed.json ]; then
    ./.venv/bin/python scripts/run_longitudinal_full.py --config letta --seed $seed \
      > logs/longitudinal-letta-seed$seed.log 2>&1
    echo "done letta seed$seed $(date +%H:%M)" >> logs/letta-batch-progress.log
  fi
}
rm -f logs/letta-batch-progress.log
run_one 7 & run_one 11 & run_one 23 &
wait
run_one 42 & run_one 99 &
wait
echo "LETTA BATCH DONE $(date +%H:%M)" >> logs/letta-batch-progress.log
