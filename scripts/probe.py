"""Classify input shapes separately from timing. Never time an instrumented build."""
from pathlib import Path
import csv, subprocess as sp, json, os, re, collections
root = Path(__file__).resolve().parents[1]
cache = root / '.cache'
os.environ.update(GOWORK='off', CGO_ENABLED='0', GOMAXPROCS='4')
cases = [
 ('volcano','pkg/scheduler/util/priority_queue.go','pkg/scheduler/actions/allocate',
  'items := make([]interface{}, len(q.queue.items), cap(q.queue.items))',
  'println("AUDIT", len(q.queue.items), cap(q.queue.items))',
  [('gradient','^BenchmarkHyperNodeGradientFnPerformance$'),('selective','^BenchmarkAllocateWithSelectivePlacementTracking$/^unrelated-jobs=100$')]),
 ('koordinator','pkg/util/cpuset/cpuset.go','pkg/scheduler/plugins/nodenumaresource',
  'return s.Filter(func(cpu int) bool { return s2.Contains(cpu) })',
  'println("AUDIT", s.Size(), s2.Size())',
  [('filter','^BenchmarkFilter_CPUBind$'),('score','^BenchmarkScore_CPUBind$')])]
rows=[]
for project, rel, pkg, match, probe, patterns in cases:
    wd=cache/project
    src=wd/rel
    original=src.read_text()
    assert original.count(match)==1, 'Expected clean pinned source'
    replacement=cache/(project+'.probe.go')
    replacement.write_text(original.replace(match,probe+'\n\t'+match))
    overlay=cache/(project+'.json')
    overlay.write_text(json.dumps({'Replace':{str(src):str(replacement)}}))
    exe=cache/(project+'.probe')
    sp.run(['go','test','-c','-overlay='+str(overlay),'-o',exe,'./'+pkg],cwd=wd,check=True)
    for case,pattern in patterns:
        result=sp.run([exe,'-test.cpu=1','-test.run=^$','-test.benchtime=1x','-test.bench='+pattern],cwd=wd,stdout=sp.PIPE,stderr=sp.STDOUT,text=True,check=True)
        hits=re.findall(r'AUDIT (\d+) (\d+)',result.stdout)
        assert hits and 'PASS' in result.stdout
        counts=collections.Counter((int(a),int(b)) for a,b in hits)
        for (a,b),n in sorted(counts.items()):
            saved=max(0,b-2*a) if project=='volcano' else max(0,a-b)
            rows.append([project,case,a,b,n,n*saved])
        print(case,len(hits),'calls',sum(r[-1] for r in rows if r[1]==case),'avoidable slots or lookups',flush=True)
with (root/'results/shapes.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['project','case','live_or_receiver','capacity_or_argument','calls','avoidable_slots_or_checks'])
    w.writerows(rows)
