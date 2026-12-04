#!/bin/bash
# n=5 seeds 纵向批跑：seed 7 已有，补 11/23/42/99 × minimal/oracle/none
# 并发 6 个进程（2 seeds 同时），每 seed 内 3 配置串行——总时长约 2×75min=2.5h
cd "$(dirname "$0")/.."

run_seed() {
  local seed=$1
  for cfg in minimal oracle none; do
    if [ ! -f results/longitudinal/$cfg-seed$seed.json ]; then
      ./.venv/bin/python scripts/run_longitudinal_full.py --config $cfg --seed $seed \
        > logs/longitudinal-$cfg-seed$seed.log 2>&1
      echo "done $cfg seed$seed $(date +%H:%M)" >> logs/seed-batch-progress.log
    fi
  done
}

rm -f logs/seed-batch-progress.log
run_seed 11 & run_seed 23 &
wait
run_seed 42 & run_seed 99 &
wait
echo "ALL SEEDS DONE $(date +%H:%M)" >> logs/seed-batch-progress.log
