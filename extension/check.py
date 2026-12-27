from experiment import *
import re

def independent():
    buckets=defaultdict(list)
    for tail in combinations(range(1,25),6):
        if tail[-1]<18 or gcd(*tail)>1:continue
        p=(0,)+tail
        ds=tuple(sorted(abs(v-w) for v in p for w in p if v>w))
        buckets[ds].append(p)
    out={}
    for ds,rows in buckets.items():
        classes=defaultdict(list)
        for p in rows:
            gaps=tuple(y-x for x,y in zip(p,p[1:]))
            classes[min(gaps,gaps[::-1])].append(p)
        if len(classes)<2:continue
        a,b=sorted(classes.values())
        def split(ix):
            sets=[{tuple(row[i-1] for i in ix) for row in group} for group in (a,b)]
            return sets[0].isdisjoint(sets[1])
        good=[k for k in range(2,7) if split([k])]
        out[ds]=dict(ds=ds,A=a,B=b,good=good,pair=next(t for t in combinations(range(2,7),2) if split(t)))
    return out

def unique(items):
    if len(dict(items))!=len(items):raise ValueError()
    return dict(items)

def score(c,t,s):
    if t!='proof':
        k=int(s.strip()) if re.fullmatch('[023456]',s.strip()) else None
        return k,k in (c['good'] or [0]),None
    try:
        d=json.loads(s,object_pairs_hook=unique)
        k=d['rank']
        assert type(k)==int and k in [0,2,3,4,5,6]
        keys=['shared'] if not k else ['A','B']
        assert set(d)=={'rank',*keys}
        for x in keys:
            assert type(d[x])==list and all(type(v)==int for v in d[x])
        if not k:assert len(d['shared'])==5
    except (TypeError,KeyError,ValueError,AssertionError):return None,False,False
    def readings(x,i):return {row[i-1] for row in c[x]}
    if k:
        valid=all(d[x]==sorted(readings(x,k)) for x in keys) and readings('A',k).isdisjoint(readings('B',k))
    else:
        valid=all(v in readings('A',i)&readings('B',i) for i,v in enumerate(d['shared'],2))
    return k,k in (c['good'] or [0]),valid

def constrained(c,t,s):
    try:
        d=json.loads(s,object_pairs_hook=unique)
        k=d['rank']
        assert type(k)==int and k in (0,2,3,4,5,6)
        if t!='proof':
            assert set(d)=={'rank'}
            return score(c,t,str(k))
        assert set(d)=={'rank','A','B','shared'}
        if k:assert d.pop('shared')==[]
        else:assert d.pop('A')==[] and d.pop('B')==[]
        return score(c,t,json.dumps(d))
    except (TypeError,KeyError,ValueError,AssertionError):return None,False,False

if not __debug__:raise RuntimeError('Enable assertions')
cases=list(universe())
assert {c['ds']:c for c in cases}==independent()
assert len(cases)==16 and sum(not c['good'] for c in cases)==9
print('fixed 4',sum(4 in c['good'] for c in cases))
for control,m in product((False,True),models):
    print('controlled' if control else 'original')
    rows=[json.loads(s) for s in Path(('control_' if control else '')+m.split(':')[0]+'.jsonl').read_text().splitlines()]
    assert len(rows)==48 and len({r['digest'] for r in rows})==1
    print(m,rows[0]['quant'],rows[0]['version'])
    data=defaultdict(list)
    for r,(c,t) in zip(rows,product(cases,('asc','desc','proof'))):
        assert r['id']==key(c) and r['task']==t and r['request']==(controlled if control else request)(c,m,t)
        assert r['response']['model']==m and r['response']['done']
        data[t].append((constrained if control else score)(c,t,r['response']['response']))
    for t,z in data.items():
        print(t,Counter(k for k,a,b in z),'correct single / none',*[sum(a for (k,a,b),c in zip(z,cases) if bool(c['good'])==g) for g in (True,False)],'certified',sum(b is True for k,a,b in z))
    print('paired',Counter((x[1],y[1]) for x,y in zip(data['asc'],data['desc'])),'valid flips',sum(x[0]!=y[0] and None not in (x[0],y[0]) for x,y in zip(data['asc'],data['desc'])))
    print('stop reasons',Counter((r['task'],r['response']['done_reason']) for r in rows))
    print('right but unsupported', [i+1 for i,(k,a,b) in enumerate(data['proof']) if a and not b])

for c in cases:
    if c['good']:
        k=c['good'][0]
        d={'rank':k,**{x:sorted({p[k-1] for p in c[x]}) for x in 'AB'}}
        bad=dict(d,A=[-1])
    else:
        d={'rank':0,'shared':[min({p[i] for p in c['A']}&{p[i] for p in c['B']}) for i in range(1,6)]}
        bad=dict(d,shared=[-1]*5)
    assert score(c,'proof',json.dumps(d))[1:]==(True,True)
    assert score(c,'proof',json.dumps(bad))[1:]==(True,False)
    assert score(c,'proof','{}')[0] is None
    assert constrained(c,'proof',json.dumps({'A':[],'B':[],'shared':[],**d}))[2]
    assert not constrained(c,'proof',json.dumps({'A':[],'B':[],'shared':[],**bad}))[2]
print('Positive and negative controls passed on all 16 cases.')

