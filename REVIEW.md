# Would this make a useful upstream contribution?

A benchmark result is evidence about the workload it ran. A maintainer also needs a reason to care about that workload and its trade-offs. These examples show what is visible in public reviews. They cannot establish why a maintainer chose one patch over another.

| Case | Public record | What it changes about this audit |
|---|---|---|
| [Volcano #4940](https://github.com/volcano-sh/volcano/pull/4940), merged | [Issue #4899](https://github.com/volcano-sh/volcano/issues/4899) describes wasted passes through unsuitable topology tiers. The PR introduced a correctness check and the large topology benchmark. | Run that upstream case before relying on a drained synthetic heap. It represents a particular problem, not every Volcano deployment. |
| [Volcano #4728](https://github.com/volcano-sh/volcano/pull/4728), merged | Replaced repeated heap pushes with a copy. An [automated review](https://github.com/volcano-sh/volcano/pull/4728#discussion_r2533033504) explicitly raised future growth costs. The final copy preserved capacity. | Measure the actual live/capacity distribution. Removing spare capacity is a trade-off. The local stress case growing from 8 to 4,096 entries regressed. |
| [Koordinator #3168](https://github.com/koordinator-sh/koordinator/pull/3168), merged | Connected to [resource fragmentation proposal #2332](https://github.com/koordinator-sh/koordinator/issues/2332). [Review](https://github.com/koordinator-sh/koordinator/pull/3168#discussion_r3861653355) covered how Pod counts are represented and tested. | Preserve the caller's choices, verify both operand orders and include the cost of the full plugin stage. |
| [Volcano #5087](https://github.com/volcano-sh/volcano/pull/5087), closed unmerged | The author reported performance measurements. The [closing comment](https://github.com/volcano-sh/volcano/pull/5087#issuecomment-4775178482) cites lack of activity and unresolved feedback. | A number cannot replace passing checks, responding to review, and maintaining the change. |
| [Koordinator #2996](https://github.com/koordinator-sh/koordinator/pull/2996), closed unmerged | Review questioned how annotations were consumed. The [closing comment](https://github.com/koordinator-sh/koordinator/pull/2996#issuecomment-5558789342) welcomed a revised submission. | Verify that the real consumer reaches the proposed optimization. Closure does not establish that a technical direction was rejected. |

## Decision criteria for follow-up work

- **Invalidation.** Capture a real missed nomination under topology churn. Record misses per scheduling cycle, tasks cleared per miss, and the fraction of scheduler CPU in this path. Keep a negative control with no lost nomination. Check the resulting placements, not just the cleared fields.
- **Clone.** Measure live length, capacity and post-clone growth on a representative scheduler run. A wide queue that is always full is a negative control. A sparse fixture only establishes a possibility.
- **Intersection.** Compare Filter and Score on identical CPU topologies at multiple sizes. Assert the same allowed nodes, scores and assigned CPU sets. Check a CPU profile before spending review time on a small fraction of the caller.
- **Publication.** Do not characterize synthetic tests as a live performance incident. [Volcano's contribution guide](https://github.com/volcano-sh/volcano/blob/cc8dae7568d7919ac5b22ef70ffc800ed3ad042d/CONTRIBUTING.md#file-an-issue) requires cluster evidence for bug reports. No live cluster was used in this audit.
