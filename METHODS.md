# Reproduction protocol

Run `make check` offline with Python 3.9+ and Make. It checks the committed tables and prints the evidence summary. To regenerate the results in a fresh copy, install Go 1.27.5, Git, Make, tar and Python, then run:

```sh
go install golang.org/x/perf/cmd/benchstat@v0.0.0-20261209194708-331cfee220ce
export PATH="$(go env GOPATH)/bin:$PATH"
make reproduce
```

Network access is needed for the two pinned GitHub repositories and Go modules. Set SOURCE_ROOT to an existing directory containing volcano/ and koordinator/ Git repositories with the pinned commits to avoid downloading source. Only committed files are exported via git archive. Keep .cache/ disposable. Reproduction overwrites results/. A full run compiles Kubernetes packages and takes several minutes and multiple GiB of storage.

## What the three measurements mean

1. Entry counts come from a single Go atomic coverage run per workload, using upstream benchmarks and the original production code. The selected blocks are pinned to the first statement of each function. See [the matching blocks](results/coverage-blocks.txt). Counts include setup and all subcases, not just timed sections. A zero rules out the measured function as the cause of a change in that run.
2. A separate Go overlay logs input cardinalities with println on the original functions. No timing from this build enters the results. The script counts potential avoided queue slots as max(0, capacity − 2 × length), and fewer membership tests as max(0, receiver size − argument size). These are logical counts, not RSS, allocator bytes or CPU time. The audit fails if independent hit counts disagree. If a different run has legitimate workload variation, investigate it before interpreting the new data.
3. The timing binaries are built without coverage or probes. Only the production diff for one target is applied per experiment. Test sources are identical to upstream. The nomination patch is retained as an unmeasured candidate. No upstream benchmark in this selection exercises its cleanup. For the other two patches, compare ten runs per variant in alternating AB/BA order with one benchmark CPU, one iteration of the heavy Volcano case per process and 200 ms targets for each Koordinator benchmark. Each Koordinator process runs Filter and Score. The raw rows are in run order for each variant. Benchstat's group comparison does not model pairing. The audit additionally reports the number of faster pairs. Treat multiple metrics as exploratory, especially small differences. No production traces, live cluster or GPU was used.

## Versions and workload provenance

- [Volcano cc8dae7](https://github.com/volcano-sh/volcano/blob/cc8dae7568d7919ac5b22ef70ffc800ed3ad042d/pkg/scheduler/actions/allocate/allocate_test.go#L5676-L5823) builds 1,000 nodes and 1,000 pending pods in 100 subgroups. The timed code includes session registration, execution and teardown. This upstream case was added in [PR 4940](https://github.com/volcano-sh/volcano/pull/4940) for [issue 4899](https://github.com/volcano-sh/volcano/issues/4899). The ordinary Allocate and selective placement cases are additional coverage controls.
- [Koordinator fe2f219](https://github.com/koordinator-sh/koordinator/blob/fe2f219647fbf82a99609b4f3645d4af9820e9f2/pkg/scheduler/plugins/nodenumaresource/plugin_benchmark_test.go#L77-L186) creates 256 node fixtures but times a single node (node-0) per iteration. The CPU binding benchmarks use 16 logical CPUs and a 4 CPU request. Spread is an extra coverage control.
- Measured on Apple M4, darwin/arm64, Go 1.27.5, CGO off. No isolation from host background load. Other hardware and Go versions can change map and slice behavior.

## Replication decision

After seeing the first Filter and Score results, we preselected a second batch of ten pairs for both plugin benchmarks. The second batch starts with the patched build and then alternates order. The same binaries are used. This checks within-host repeatability only. Both batches are reported individually; no selecting the faster one or pooling to obtain a smaller p-value. For the original and reverse batches, see [numa](results/numa.stats.txt) and [confirm](results/confirm.stats.txt). Raw elapsed times include background noise. The first batch and replication are separate from the custom microbenchmarks that motivated this investigation.

## Paired sensitivity check

For each benchmark, row i in the baseline corresponds to row i in the patch file. Preserve the acquisition order. Exclude ties and double the smaller binomial tail under independent fair signs, capped at one. This exploratory check assumes independent pairs. Drift can violate that assumption. The offline script does not regenerate benchstat summaries or authenticate sample order.
