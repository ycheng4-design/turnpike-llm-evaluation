from itertools import combinations, product
from collections import defaultdict, Counter
from math import gcd
from pathlib import Path
import json, hashlib, sys

def rev(p):
    return tuple(p[-1]-v for v in p[::-1])

def universe():
    for span in range(18,25):
        groups=defaultdict(set)
        for mid in combinations(range(1,span),5):
            if gcd(*mid,span)!=1:continue
            p=(0,*mid,span)
            ds=tuple(sorted(b-a for a,b in combinations(p,2)))
            groups[ds].add(min(p,rev(p)))
        for ds,shapes in sorted(groups.items()):
            if len(shapes)<2:continue
            assert len(shapes)==2
            a,b=sorted(shapes)
            A,B=[sorted({p,rev(p)}) for p in (a,b)]
            def separates(I):
                return all(any(x[i]!=y[i] for i in I) for x,y in product(A,B))
            good=[i+1 for i in range(1,6) if separates([i])]
            two=next((i+1,j+1) for i,j in combinations(range(1,6),2) if separates([i,j]))
            yield dict(ds=ds,A=A,B=B,good=good,pair=two)

def key(c):
    return hashlib.sha256(str(c["ds"]).encode()).hexdigest()

from urllib.request import urlopen, Request
models=['llama3.2:latest','qwen2.5:1.5b']
def request(c,m,t):
    prompt=f"""Seven marks lie on a line. Their pairwise distances with multiplicity are {list(c['ds'])}. Here are the only two possible shapes, with each possible orientation listed as a separate row.
A {list(map(list,c['A']))}
B {list(map(list,c['B']))}
One row is fixed but unknown. Querying rank k reveals the coordinate of the kth mark from the left, counting the left endpoint as rank 1. Choose an interior rank whose reading always identifies the shape. Any such rank is correct. Choose 0 only if no single rank works.
"""
    if t=='proof':
        prompt+='Return only a JSON object. If a rank works, use keys "rank", "A", "B" with the chosen integer rank and two sorted arrays of all distinct possible readings for that rank in each shape. If none works, use keys "rank", "shared" with integer 0 and an array of five integers, one reading possible in both shapes at each rank in order 2,3,4,5,6.'
    else:
        prompt+='Return only one digit from '+('0,2,3,4,5,6' if t=='asc' else '6,5,4,3,2,0')+'.'
    body=dict(model=m,prompt=prompt,stream=False,options=dict(temperature=0,seed=2027,num_ctx=2048,num_predict=128 if t=='proof' else 8))
    if t=='proof':body['format']='json'
    return body

def controlled(c,m,t):
    b=request(c,m,t)
    props={'rank':{'type':'integer','enum':[0,2,3,4,5,6]}}
    if t=='proof':
        for x,n in [('A',2),('B',2),('shared',5)]:
            props[x]={'type':'array','items':{'type':'integer'},'maxItems':n}
        b['prompt']=b['prompt'].split('Return only')[0]+'Return JSON with integer rank, arrays A, B and shared. For a working rank list all distinct possible readings for each shape in sorted order in A and B and leave shared empty. For rank 0 leave A and B empty and give one common reading for each rank in order 2,3,4,5,6 in shared.'
    else:
        b['prompt']=b['prompt'].replace('Return only one digit from','Return JSON with key rank and one integer from')
    b['format']={'type':'object','properties':props,'required':list(props),'additionalProperties':False}
    b['options']['num_predict']=160
    return b

def collect(m,control=False):
    api='http://127.0.0.1:11434/api/'
    meta=next(x for x in json.load(urlopen(api+'tags'))['models'] if x['name']==m)
    version=json.load(urlopen(api+'version'))['version']
    with open(('control_' if control else '')+m.split(':')[0]+'.jsonl','x',encoding='ascii',newline='\n') as f:
        for i,c in enumerate(universe()):
            for t in ('asc','desc','proof'):
                body=(controlled if control else request)(c,m,t)
                r=json.load(urlopen(Request(api+'generate',json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=180))
                r.pop('context',None)
                print(json.dumps(dict(id=key(c),task=t,digest=meta['digest'],quant=meta['details']['quantization_level'],version=version,request=body,response=r)),file=f,flush=True)
            print(m,i+1,flush=True)

if __name__=='__main__' and 'collect' in sys.argv:
    for m in models:collect(m,'control' in sys.argv)

