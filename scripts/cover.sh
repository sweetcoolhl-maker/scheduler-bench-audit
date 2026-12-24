#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
export CGO_ENABLED=0 GOWORK=off GOMAXPROCS=4
function measure() {
 local id=$1 bench=$2
 echo "coverage $id"
 "$root/.cache/$project.cover" -test.run '^$' -test.bench "$bench" -test.benchtime=1x -test.cpu 1 -test.coverprofile="$root/.cache/$id.cov" > "$root/.cache/$id.log" 2>&1
 grep '^Benchmark' "$root/.cache/$id.log"
}
project=volcano
cd "$root/.cache/$project"
go test -c -covermode=atomic -coverpkg=./pkg/scheduler/actions/allocate,./pkg/scheduler/util -o "$root/.cache/$project.cover" ./pkg/scheduler/actions/allocate
measure allocate '^BenchmarkAllocate$'
measure selective '^BenchmarkAllocateWithSelectivePlacementTracking$/^unrelated-jobs=100$'
measure gradient '^BenchmarkHyperNodeGradientFnPerformance$'
project=koordinator
cd "$root/.cache/$project"
go test -c -covermode=atomic -coverpkg=./pkg/util/cpuset,./pkg/scheduler/plugins/nodenumaresource -o "$root/.cache/$project.cover" ./pkg/scheduler/plugins/nodenumaresource
measure filter '^BenchmarkFilter_CPUBind$'
measure score '^BenchmarkScore_CPUBind$'
measure spread '^BenchmarkTakeCPUsWithSpread$'
