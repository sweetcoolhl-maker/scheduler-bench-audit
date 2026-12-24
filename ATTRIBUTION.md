# Attribution

The three local experimental diffs contain context from [Volcano](https://github.com/volcano-sh/volcano) and [Koordinator](https://github.com/koordinator-sh/koordinator). Both pinned projects use Apache-2.0. See [the upstream license](UPSTREAM-LICENSE) and [exact revisions](METHODS.md). The changes are independent experiments, not merged upstream changes. No endorsement is implied.

- Volcano priority_queue.go and allocate.go — Copyright The Kubernetes Authors and The Volcano Authors. Local changes introduce an unordered visitor, use it for cleanup, or bound copied capacity.
- Koordinator cpuset.go — Copyright The Koordinator Authors and The Kubernetes Authors. The local change iterates over the smaller set.

OpenAI Codex assisted with the patches, audit scripts, local experiments and write-up. All fixtures here come from the referenced upstream projects. No customer data, credentials or production trace is required.
