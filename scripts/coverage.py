from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]
with (root/'results/coverage.csv').open('w') as f, (root/'results/coverage-blocks.txt').open('w') as evidence:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['benchmark','target','entry_count'])
 for key in ['allocate','selective','gradient','filter','score','spread']:
  lines=(root/'.cache'/f'{key}.cov').read_text().splitlines()
  targets={'invalidateSubJobNomination':'/actions/allocate/allocate.go:920.2,','PriorityQueue.Clone':'/util/priority_queue.go:79.2,'} if key in ('allocate','selective','gradient') else {'CPUSet.Intersection':'/util/cpuset/cpuset.go:201.2,'}
  for name,suffix in targets.items():
   hits=[l for l in lines if suffix in l]
   assert len(hits)==1,(key,suffix)
   print(key,hits[0],file=evidence)
   w.writerow([key,name,int(hits[0].split()[-1])])
