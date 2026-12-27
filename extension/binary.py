import experiment as e
import json,sys
from pathlib import Path
from urllib.request import urlopen,Request
from collections import Counter

def trials(m,mirror=False):
    for j,c in enumerate(e.universe()):
        for k in range(2,7):
            a,b=[{p[k-1] for p in c[x]} for x in ('A','B')]
            if a&b and a^b:break
        else:continue
        for v in sorted([min(a&b),min(a^b)]):
            idx,val=(8-k,c['ds'][-1]-v) if mirror else (k,v)
            body=e.controlled(c,m,'asc')
            body['prompt']=body['prompt'].split('Choose an interior')[0]+f'At rank {idx}, could the reading {val} occur in both shapes? Return JSON with integer answer 1 for yes or 0 for no.'
            body['format']['properties']={'answer':{'type':'integer','enum':[0,1]}}
            body['format']['required']=['answer']
            yield body,int(v in a&b)

base={}
for mirror,m in e.product((False,True),e.models):
    print('mirror' if mirror else 'original')
    path=Path(('mirror_' if mirror else 'paired_')+m.split(':')[0]+'.jsonl')
    if 'collect' in sys.argv and not path.exists():
        api='http://127.0.0.1:11434/api/'
        meta=next(x for x in json.load(urlopen(api+'tags'))['models'] if x['name']==m)
        version=json.load(urlopen(api+'version'))['version']
        with path.open('x',encoding='ascii',newline='\n') as f:
            for body,y in trials(m,mirror):
                r=json.load(urlopen(Request(api+'generate',json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=180))
                r.pop('context',None)
                print(json.dumps(dict(request=body,response=r,version=version,digest=meta['digest'],quant=meta['details']['quantization_level'])),file=f,flush=True)
    scores=[]
    rows=[json.loads(line) for line in path.read_text().splitlines()]
    assert len(rows)==28
    for r,(body,y) in zip(rows,trials(m,mirror)):
        assert r['request']==body and r['response']['done'] and r['response']['model']==m
        d=json.loads(r['response']['response'])
        assert set(d)=={'answer'} and type(d['answer'])==int and d['answer'] in (0,1)
        scores.append((y,d['answer']))
    print(m,Counter(scores),'pairs both right',sum(x==y and z==w for (x,y),(z,w) in zip(scores[::2],scores[1::2])))
    if not mirror:
        base[m]=scores
    else:
        print('same decision',sum(x==y for x,y in zip(base[m],scores)), 'all four correct',sum(all(a==b for a,b in base[m][i:i+2]+scores[i:i+2]) for i in range(0,28,2)))

