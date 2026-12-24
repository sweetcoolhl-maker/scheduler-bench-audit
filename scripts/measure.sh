#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export GOMAXPROCS=4
bench() {
 local project=$1 pattern=$2 duration=$3 id=$4
 for rev in base patch;do : > results/$id.$rev.txt;done
 for i in {1..10};do
   order="base patch";if ((i%2==0));then order="patch base";fi
   for rev in $order;do
     log=".cache/$id.$rev.$i.log"
     .cache/$project.$rev -test.run '^$' -test.bench "$pattern" -test.benchtime "$duration" -test.cpu 1 -test.benchmem -test.timeout 120s >"$log" 2>&1
     grep -q '^PASS$' "$log"
     grep '^Benchmark' "$log" |grep 'ns/op' >> "results/$id.$rev.txt"
   done
   echo "$id $i"
 done
 benchstat "results/$id.base.txt" "results/$id.patch.txt" > "results/$id.stats.txt"
}
bench volcano '^BenchmarkHyperNodeGradientFnPerformance$' 1x gradient
bench koordinator '^Benchmark(Filter|Score)_CPUBind$' 200ms numa
