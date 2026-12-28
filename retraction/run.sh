#!/bin/sh
# Rebuilds results.csv. Needs a C compiler and about 2 GB of memory.
set -e
cd "$(dirname "$0")"
cc -O3 -o retract retract.c
echo "items,sets,hot,seed,support_entries,withdrawn_support,withdrawn_lineage,actions_support,actions_lineage,time_mean_us,time_p50_us,time_p99_us,scan_us,mismatches" > results.csv
for n in 100000 1000000 10000000 30000000; do
  for r in 1 2 3; do
    for hot in 0 100; do
      for seed in 1 2 3; do ./retract $n $r 5000 $seed $hot >> results.csv; done
    done
  done
done
