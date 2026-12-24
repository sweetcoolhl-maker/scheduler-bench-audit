"""Cross-check coverage, probe counts and raw benchmark records offline."""
import csv
import math
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def rows(name):
    with (OUT / name).open() as f:
        return list(csv.DictReader(f))


def validate(coverage, shapes):
    hits = {(r["benchmark"], r["target"]): int(r["entry_count"]) for r in coverage}
    if len(hits) != 9 or len(coverage) != 9:
        raise ValueError("Expected nine distinct benchmark/target pairs")
    for name, method in [("gradient","PriorityQueue.Clone"), ("selective","PriorityQueue.Clone"),
                         ("score","CPUSet.Intersection"), ("filter","CPUSet.Intersection")]:
        subset = [r for r in shapes if r["case"] == name]
        if not subset or sum(int(r["calls"]) for r in subset) != hits[name, method]:
            raise ValueError(f"{name}: probe and coverage disagree; check workload variability")
        for r in subset:
            a, b, n = (int(r[k]) for k in ("live_or_receiver", "capacity_or_argument", "calls"))
            if min(a,b)<0 or n<1:
                raise ValueError("Impossible shape")
            saving = max(0,b-2*a) if method == "PriorityQueue.Clone" else max(0,a-b)
            if saving*n != int(r["avoidable_slots_or_checks"]):
                raise ValueError("Inconsistent potential saving")
    return hits


def sign_test(old, new):
    """Two-sided exact sign test on ordered pairs, excluding ties."""
    if len(old) != len(new):
        raise ValueError("Unequal sample counts")
    wins = sum(b < a for a, b in zip(old, new))
    losses = sum(b > a for a, b in zip(old, new))
    n = wins + losses
    tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1))
    return wins, n, min(1.0, 2 * tail / 2**n)


def samples(path, group=None):
    data = {}
    for line in path.read_text().splitlines():
        m = re.fullmatch(r"(Benchmark\S+)\s+[1-9]\d*\s+(\d+(?:\.\d+)?) ns/op\s+(\d+) B/op\s+(\d+) allocs/op", line)
        if not m or not 0 < float(m[2]) < math.inf:
            raise ValueError(f"Malformed result in {path}")
        data.setdefault(m[1], []).append(float(m[2]))
    if not data or any(len(v) != 10 for v in data.values()):
        raise ValueError("Expected 10 runs of each benchmark")
    if group is not None:
        expected = ({"BenchmarkHyperNodeGradientFnPerformance"} if group == "gradient"
                    else {"BenchmarkFilter_CPUBind", "BenchmarkScore_CPUBind"})
        if set(data) != expected:
            raise ValueError(f"Unexpected benchmark for {group}")
    return data


def main():
    shapes = rows("shapes.csv")
    hits = validate(rows("coverage.csv"), shapes)
    print("case        calls   eligible calls    potential saving")
    for case in ("gradient","selective","filter","score"):
        group = [r for r in shapes if r["case"]==case]
        calls = sum(int(r["calls"]) for r in group)
        eligible = sum(int(r["calls"]) for r in group if int(r["avoidable_slots_or_checks"])>0)
        saving = sum(int(r["avoidable_slots_or_checks"]) for r in group)
        unit = "slots" if group[0]["project"] == "volcano" else "membership checks"
        print(f"{case:10} {calls:6} {eligible:16} {saving:15} {unit}")
    for (case, method), n in hits.items():
        if not n:
            print(f"UNEXERCISED: {case} / {method}")
    for group in ("gradient","numa","confirm"):
        base, patch = [samples(OUT / f"{group}.{rev}.txt", group) for rev in ("base","patch")]
        if base.keys() != patch.keys() or len(base)!=(1 if group=="gradient" else 2):
            raise ValueError("Mismatched benchmark names")
        for name, old in base.items():
            new = patch[name]
            a, b = statistics.median(old), statistics.median(new)
            wins, n, p = sign_test(old, new)
            print(f"{group} / {name}: {a:g} -> {b:g} ns/op ({100*(b/a-1):+.2f}%); {wins}/{n} non-tied pairs faster, sign test p={p:.4f}")


if __name__=="__main__":
    main()
