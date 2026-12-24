# Scheduler Bench Audit

**Do upstream scheduler benchmarks exercise the optimization we want to ship?** This small reproducible audit checks three proposed changes in Volcano and Koordinator. It records benchmarks that miss the proposed change as well as the ones that reach it.

[Methods & pinned sources](METHODS.md) · [Review precedents](REVIEW.md) · [Raw measurements](results/) · [Candidate patches](patches/) · [中文摘要](README.zh.md)

## 5,151 calls, zero opportunities

Volcano's [topology benchmark](https://github.com/volcano-sh/volcano/blob/cc8dae7568d7919ac5b22ef70ffc800ed3ad042d/pkg/scheduler/actions/allocate/allocate_test.go#L5676-L5823) sets up 1,000 nodes and 1,000 pending Pods. A proposed clone optimization limits copied capacity to twice the number of live elements. Ordinary function coverage looked promising. The input distribution changed the conclusion.

| Live entries | Source capacity | Clone calls | Proposed capacity | Slots saved |
|---:|---:|---:|---:|---:|
| 10 | 16 | 5,150 | min(16, 20) = 16 | 0 |
| 100 | 143 | 1 | min(143, 200) = 143 | 0 |

The original and patched benchmark medians were 4.460 and 4.751 seconds respectively. The timing difference is inconclusive (p=0.105, 10 runs each). The [shape data](results/shapes.csv) give a stronger explanation: **none of the observed copies would allocate fewer slots**. A microbenchmark with a nearly empty queue measures a different workload. [Benchstat output](results/gradient.stats.txt)

## Three different evidence levels

| Change | What the upstream workload actually did | Disposition |
|---|---|---|
| Remove sorting from nomination cleanup | None of the three selected Volcano benchmarks called the cleanup. | No timing claim. Find a workload that loses nominations. |
| Bound heap clone capacity | 5,151 calls in the topology benchmark and three in selective placement. Zero capacity reductions. | Defer until real sparse copies are demonstrated. |
| Intersect the smaller CPU set | In the one-iteration probe, Filter can skip 80 membership checks and Score can skip 16. | See both measurement batches below. |

## NUMA plugin timings

Times in µs per invocation on one node from a 256-node fixture. Lower is better. Each batch contains 10 runs per variant, alternated in pairs. Batch 2 reverses the initial order.

| Stage | Batch 1 base → patch | Batch 2 base → patch |
|---|---:|---:|
| Filter | 53.89 → 50.52 (−6.27%, p=0.007) | 55.55 → 50.33 (−9.40%, p=0.004) |
| Score | 14.91 → 13.95 (−6.43%, p=0.029) | 14.48 → 14.08 (−2.74%, p=0.123) |

Filter improved in 8/10 pairs in each batch. Score did not reproduce a statistically clear difference in the second batch. Allocation counts remained unchanged. Only the Filter result merits further investigation on a second host.

[Batch 1](results/numa.stats.txt) · [Batch 2](results/confirm.stats.txt) · [Coverage](results/coverage.csv)

### How sensitive is the result to the test?

The table uses benchstat. As a sensitivity check, an exact two-sided paired sign test gives **p = 0.1094** for Filter in each batch (8 wins out of 10). This test uses only the direction within each pair and discards the size of the difference. The evidence depends on the analysis method. Both batches ran on the same machine.

## Run it

With Python 3.9+ and Make, clone the repository and run the first command below. Compare the printed medians, eligible calls and sign tests with the tables above. The second command replaces the local measurements. Use a fresh checkout for it.

```sh
make check        # offline validation and summary
make reproduce    # rebuild and remeasure, see METHODS.md for prerequisites
```

The audit uses three separate builds: coverage counters for entry counts, probes for operand shapes, and ordinary builds for timing. The upstream benchmark bodies remain unchanged. The fixtures are synthetic. There is no claim of production or GPU speedup.

[Sources and AI assistance](ATTRIBUTION.md)
