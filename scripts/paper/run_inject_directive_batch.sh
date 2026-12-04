#!/bin/bash
# mem0-inject-directive（决定性缺失格 injection×directive）× 5 seeds，3+2 并发
cd "$(dirname "$0")/../.."

run_one() {
  local seed=$1
  if [ ! -f results/longitudinal/mem0-inject-directive-seed$seed.json ]; then
    PYTHONPATH=. MEM0_TELEMETRY=false ./.venv/bin/python scripts/paper/run_longitudinal_full.py \
      --config mem0-inject-directive --seed $seed \
      > logs/longitudinal-mem0-inject-directive-seed$seed.log 2>&1
    echo "done seed$seed rc=$? $(date +%H:%M)" >> logs/inject-directive-progress.log
  fi
}

rm -f logs/inject-directive-progress.log
run_one 7 & run_one 11 & run_one 23 &
wait
run_one 42 & run_one 99 &
wait
echo "INJECT-DIRECTIVE BATCH DONE $(date +%H:%M)" >> logs/inject-directive-progress.log
