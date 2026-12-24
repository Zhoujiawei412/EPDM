from sim import read,save,P,sha
from gate import normalize,check
import sys
sys.path.insert(0,str(P.parent/'taskF2'))
from language_check import l,parse,key
for f,h in read('lock.json').items():assert sha(f)==h
names=['D2','F3 本地','直接 GPT + D2','直接 GPT + F3','词表 GPT + D2','词表 GPT + F3']
def run(qs):
 batch=[];rows=[]
 for t in qs:
    s=t['text'];z=normalize(s);a,b=t['answers'][:2];gold=parse(t['expected'],'')
    cards=[l.parse_request(x)['card'] for x in [s,z]]+[parse(v,u) for v in [a,b] for u in [s,z]]
    reasons=[['ASK'] if not c else check(s,c) if j%2 else [] for j,c in enumerate(cards)]
    batch.append(dict(card=gold or l.card('M',[])))
    batch.extend(dict(card=c or l.card('M',[])) for c in cards)
    rows.append(dict(id=t['id'],text=s,normalized=z,expected=t['expected'],terms=bool(t.get('terms')),answers=[a,b],cards=cards[:2],methods=[dict(reason=r,exact=key(c)==key(gold)) for r,c in zip(reasons,cards)]))
 results=l.run(batch)
 for j,t in enumerate(rows):
    gold,*out=results[7*j:7*j+7]
    if t['expected']!='ASK':assert 'error' not in gold
    t['reference']=gold['out'] if t['expected']!='ASK' else None
    for v,o in zip(t['methods'],out):
        if not v['reason'] and o.get('error'):v['reason']=[o['error']]
        ok=not v['reason']
        v.update(ok=ok,grades=o['out'] if ok else [],match=ok and o['out']==t['reference'])
 return rows
def summary(rows):
 out=[]
 for i,n in enumerate(names):
    num=[q['methods'][i] for q in rows if q['expected']!='ASK'];ask=[q['methods'][i] for q in rows if q['expected']=='ASK']
    out.append(dict(method=n,n=len(num),a=len(ask),exact=sum(v['exact'] for v in num),executed=sum(v['ok'] for v in num),matched=sum(v['match'] for v in num),leak=sum(bool(v['grades']) for v in ask),miss=sum(v['ok'] for v in ask),strict=sum(v['match'] and v['exact'] for v in num)))
 return out
if __name__=='__main__':
 qs=sorted(read('blind1.json')['tasks'],key=lambda x:x['id']);gold=read('key.json')
 ans=[]
 for i in range(2):
    a=read(f'answer{i}.json')
    assert [q['id'] for q in a]==[q['id'] for q in read(f'blind{i}.json')['tasks']]
    ans.append({v['id']:v['answer'] for v in a})
 assert len(gold)==len(qs)==len(ans[0])==len(ans[1])==32
 for q in qs:q.update(expected=gold[q['id']],answers=[a[q['id']] for a in ans])
 tests=run(qs);dev=run(read('../taskF2/新题逐项.json'))
 save('逐题.json',tests+dev)
 groups={'新题':tests,'命中':[q for q in tests if q['terms']],'未命中':[q for q in tests if not q['terms']],'开发':dev}
 save('语言.json',{k:summary(g) for k,g in groups.items()})
 for g in [tests,dev]:
    for t in summary(g):print(*t.values())
    for q in g:
        v=q['methods'][1]
        if (v['ok'] and q['expected']=='ASK') or q['id'] in ['F01','F12','F09','F15','F17']:print(q['id'],q['text'],q['normalized'],len(v['grades']),v['reason'],len(q['methods'][3]['grades']))
