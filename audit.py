"""Verify the archive without using a model or network."""
import hashlib,json,sys
from pathlib import Path
from collections import defaultdict,Counter
from itertools import combinations
from ast import literal_eval
if not __debug__: raise SystemExit("Run without -O")
print(sys.version)
for line in Path("SHA256SUMS").read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name

def mirror(a):return tuple(a[-1]-x for x in a[::-1])
groups=defaultdict(set)
for five in combinations(range(1,17),5):
    for end in range(five[-1]+1,18):
        a=(0,*five,end)
        groups[tuple(sorted(y-x for x,y in combinations(a,2)))].add(a)
cases={}
for ds,layouts in groups.items():
    shapes={min(p,mirror(p)) for p in layouts}
    if len(shapes)<2:continue
    assert len(shapes)==2
    a,b=shapes
    def values(p,i):return {p[i],mirror(p)[i]}
    cases[ds]={i+1 for i in range(1,6) if values(a,i).isdisjoint(values(b,i))} or {0}
assert len(cases)==14 and sum(0 in v for v in cases.values())==8
print("14 ambiguous inputs. Fixed rank 4:",sum(4 in v for v in cases.values()),"Always none: 8")
def check(name):
    rows=[json.loads(x) for x in Path(name).read_text().splitlines()]
    assert len(rows)==56
    scores={}
    for r in rows:
        fmt,mode=r['format'],r['mode']
        p=r['request']['prompt']
        lines=p.splitlines()
        ds=tuple(literal_eval(lines[1].split('Distances: ')[1]))
        assert ds in cases and 0<r['tokens']<2032
        if mode=='assisted':
            assert {tuple(literal_eval(x)) for x in lines[3:-1]}==groups[ds]
        else: assert len(lines)==3
        label='0' if fmt=='raw' else 'NONE'
        assert 'answer '+label+'.' in p
        token=r['answer'].strip()
        rank={label:0,**{str(i):i for i in range(2,7)}}.get(token)
        scores[fmt,mode,ds]=(rank,rank in cases[ds])
    print(name)
    for mode in ('distances','assisted'):
        pairs=[(scores['raw',mode,d],scores['control',mode,d]) for d in cases]
        for fmt,s in zip(('raw','control'),zip(*pairs)):
            print(mode,fmt,sum(x[1] for x in s),'/14',Counter(x[0] for x in s))
        flips=sum(bool(a and b and a!=b) for (a,_),(b,_) in pairs)
        delta=abs(sum(x-y for (_,x),(_,y) in pairs))
        print("Rank flips",flips,"absolute score difference",delta,"paired correctness",Counter((x,y) for (_,x),(_,y) in pairs))
        if mode=='distances': print("Joint prediction met:",flips>=10 and delta<=1)
    return rows
a=check('original.jsonl')
b=check(sys.argv[1] if len(sys.argv)>1 else 'repeat.jsonl')
assert all(x['request']==y['request'] for x,y in zip(a,b))
print("Identical raw answers",sum(x['answer']==y['answer'] for x,y in zip(a,b)),"of 56")

