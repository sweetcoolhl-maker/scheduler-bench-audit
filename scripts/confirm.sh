#!/usr/bin/env bash
# Replication: reverse the initial order; keep both plugin cases, duration and all ten pairs.
set -euo pipefail
cd "$(dirname "$0")/.."
export GOMAXPROCS=4
for v in base patch;do : > results/confirm.$v.txt;done
for i in {1..10};do
 order="patch base";if ((i%2==0));then order="base patch";fi
 for v in $order;do
  file=".cache/confirm.$v.$i.log"
  .cache/koordinator.$v -test.run '^$' -test.bench '^Benchmark(Filter|Score)_CPUBind$' -test.benchtime 200ms -test.cpu 1 -test.benchmem -test.timeout 120s > "$file" 2>&1
  grep -q '^PASS$' "$file"
  grep '^Benchmark' "$file" | grep 'ns/op' >> "results/confirm.$v.txt"
 done
done
benchstat results/confirm.base.txt results/confirm.patch.txt > results/confirm.stats.txt
