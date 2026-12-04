#!/bin/bash
# mem0 对比批跑：mem0 / mem0-inject × 5 seeds，2 并发
cd "$(dirname "$0")/.."

run_pair() {
  local seed=$1
  for cfg in mem0 mem0-inject; do
    if [ ! -f results/longitudinal/$cfg-seed$seed.json ]; then
      MEM0_TELEMETRY=false ./.venv/bin/python scripts/run_longitudinal_full.py --config $cfg --seed $seed \
        > logs/longitudinal-$cfg-seed$seed.log 2>&1
      echo "done $cfg seed$seed $(date +%H:%M)" >> logs/mem0-batch-progress.log
    fi
  done
}

rm -f logs/mem0-batch-progress.log
run_pair 7 & run_pair 11 &
wait
run_pair 23 & run_pair 42 &
wait
run_pair 99 &
echo "MEM0 BATCH DONE $(date +%H:%M)" >> logs/mem0-batch-progress.log
