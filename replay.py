from pathlib import Path
import json,urllib.request,sys
def api(path,data=None):
    req=urllib.request.Request('http://127.0.0.1:11434/api/'+path,None if data is None else json.dumps(data).encode(),{'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=180) as r:
        return json.load(r)
def run(dest):
    version=api('version')['version']
    digest=next(x['digest'] for x in api('tags')['models'] if x['name']=='llama3.2:latest')
    if digest!='a80c4f17acd55265feec403c7aef86be0c25983ab279d83f3bcd3abbcb5b8b72' or version!='0.40.25':
        raise RuntimeError('Runtime or model differs')
    with Path(dest).open('x',encoding='utf8') as out:
        for i,line in enumerate(Path('original.jsonl').read_text().splitlines()):
            row=json.loads(line)
            req=row['request']
            assert req['model']=='llama3.2:latest' and set(req)=={'model','prompt','stream','options'}
            res=api('generate',req)
            assert res['done'] and res['prompt_eval_count']+16 < 2048
            row.update(answer=res['response'],tokens=res['prompt_eval_count'],created=res['created_at'])
            out.write(json.dumps(row)+'\n')
            out.flush()
            print(i+1,repr(row['answer']),flush=True)
if __name__=='__main__':run(sys.argv[1])

