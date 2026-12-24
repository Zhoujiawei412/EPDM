"""Package a label-free replication; score returned answer rows without external calls."""
from make import *
import sys,json,re,subprocess
from collections import defaultdict,Counter
def packages():
    x=load(P/'输入.json')
    texts=x['texts']+load(P/'迁移题.json')
    terms=load(P/'glossary.json')
    jobs=[]
    prompt='将原句解析成紧凑硬条件。M采煤机，P潜油泵，C充电电缆。S拉伸强度，R体积电阻率，L断裂伸长率，T损耗角正切。输出场景和空格分隔的条件，单位只用 MPa、kPa、Ω·m、Ω·cm、%，无量纲不写单位；数字可用e记法，比较符用ASCII。例如 M S>=10MPa L[200,350]%。语义不明只输出ASK。不得凭空补值。'
    for j,t in enumerate(texts):
        for name in ['direct','terms']:
            extra={k:v for k,v in terms.items() if k in t} if name=='terms' else {}
            jobs.append(dict(id=f'{name}-{j+1:02}',prompt=prompt,text=t,terms=extra))
    for j,m,ops,rows in x['tables']:
        jobs.append(dict(id=f'table-{j:02}',prompt='每行两个观测须同时通过对应条件。仅有未知时标U，已见任一违反标N，全部已知且通过标Y。按行顺序仅输出连续字母，问号代表未知。',columns=m,conditions=ops,values=rows))
    return jobs
def score(answers):
    # Run only after respondent file is closed. Missing responses are failures.
    from language import decode,sig,run
    jobs=packages();truth=load(P/'解析逐句.json')[::3];tables=load(P/'匿名逐表.json')
    assert len({x['id'] for x in answers})==len(answers)
    lookup={x['id']:x['answer'] for x in answers}
    assert set(lookup)<=set(x['id'] for x in jobs)
    counts=defaultdict(Counter)
    for j in jobs:
        name,k=j['id'].split('-');i=int(k)-1
        a=lookup.get(j['id'],'').strip()
        if name=='table':
            b=tables[i]['gold'];s=counts['table'];s['total']+=len(b)
            if re.fullmatch('[YNU]+',a) and len(a)==len(b):s['correct']+=sum(x==y for x,y in zip(a,b))
            continue
        t=truth[i];s=counts[name+'_'+t['style']];s['total']+=1
        try:c=decode(a,t['text']);valid=sig(c)==sig(t['ref'])
        except Exception:s['invalid']+=1;continue
        s['correct']+=int(valid)
    return dict(counts)
if __name__=='__main__':
 if len(sys.argv)==1:
    save('无答案复测包.json',packages())
    print(len(packages()))
 else:
    print(json.dumps(score(load(Path(sys.argv[1]))),ensure_ascii=False,indent=2))

