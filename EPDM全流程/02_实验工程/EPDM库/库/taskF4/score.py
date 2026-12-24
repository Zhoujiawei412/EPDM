from prepare import *
import sys,re,copy
sys.path.insert(0,str(R.parent/'taskF3'))
from candidate import l,draft,check,normalize
for f,h in load('lock.json').items():assert sha(f)==h
labels=['D2','F3 本地','加强本地','直接 GPT + F3','词表 GPT + F3']
def decode(a,t):
 if a=='ASK':return None
 z=a.split();rules=[]
 for part in z[1:]:
    m=re.fullmatch(r'([SLRT])\[([\d.eE+-]+),([\d.eE+-]+)\](MPa|kPa|Ω·cm|Ω·m|%|1)?',part)
    if m:rules.append([m[1],'区间',m[2],m[4] or '1',m[3]])
    else:
        m=re.fullmatch(r'([SLRT])(>=|<=|>|<)([\d.eE+-]+)(MPa|kPa|Ω·cm|Ω·m|%|1)?',part)
        if not m:raise ValueError(part)
        rules.append([m[1],m[2],m[3],m[4] or '1'])
 return l.card(z[0],rules,t)
def canonical(c):
 if not c:return None
 s,g,rs=l.sig(c);out={}
 for m,k,op,v,h,u,*extra in rs:
    key=(m,k,u,*extra);a=out.setdefault(key,[])
    if op=='区间':a.extend([('>=',v),('<=',h)])
    else:a.append((op,v))
 return s,g,{k:frozenset(v) for k,v in out.items()}
def batch(qs):
 pack=[];rows=[]
 for q in qs:
    t=q['text'];n=normalize(t);gold=decode(q['expected'],'')
    local=[l.parse_request(x)['card'] for x in [t,n]]
    d=draft(t);cards=local+[d['card']]+[decode(a,n) for a in q['answers']]
    pack.append(dict(card=gold or l.card('M',[])))
    methods=[]
    for i,c in enumerate(cards):
        reason=['ASK'] if not c else [] if i==0 else d['questions'] if i==2 else check(t,c)
        methods.append(dict(reason=reason,syntax=bool(c and gold and l.sig(c)==l.sig(gold)),semantic=bool(c and gold and canonical(c)==canonical(gold)),card=c))
        pack.append(dict(card=c or l.card('M',[])))
    rows.append(dict(**q,methods=methods))
 res=l.run(pack)
 for j,row in enumerate(rows):
    ref,*out=res[j*6:j*6+6];numeric=row['expected']!='ASK'
    if numeric:assert not ref.get('error'),(row['id'],ref)
    row['ref']=ref['out'] if numeric else None
    for v,r in zip(row['methods'],out):
        if not v['reason'] and r.get('error'):v['reason']=[r['error']]
        ok=not v['reason'];grades=r['out'] if ok else []
        v.update(ok=ok,grades=grades,match=ok and grades==row['ref'],passed=ok and v['semantic'] and grades==row['ref'])
    # Preview only. No grades are released in this record before confirmation.
    a,b=[row['methods'][i] for i in (2,3)]
    row['route']='补充条件' if not a['ok'] and not b['ok'] else '核对分歧' if not (a['ok'] and b['ok'] and canonical(a['card'])==canonical(b['card'])) else '待确认'
 return rows
def summary(qs):
 out=[]
 for j,m in enumerate(labels):
    a=[q['methods'][j] for q in qs if q['expected']!='ASK'];b=[q['methods'][j] for q in qs if q['expected']=='ASK']
    out.append(dict(method=m,n=len(a),ask=len(b),**{k:sum(x[k] for x in a) for k in ['syntax','semantic','ok','match','passed']},leak=sum(bool(x['grades']) for x in b),empty=sum(x['ok'] and not x['grades'] for x in b)))
 return out
if __name__=='__main__':
 keys=load('gold.json');answers=[]
 for i in range(2):
    a=load(f'reply{i}.json');qs=load(f'questions{i}.json')['tasks']
    assert len(a)==len({x['id'] for x in a})==40 and [x['id'] for x in a]==[q['id'] for q in qs]
    answers.append({v['id']:v['answer'] for v in a})
 new=batch([dict(id=q['id'],text=q['text'],expected=keys[q['id']]['answer'],attachment=keys[q['id']]['attachment'],terms=bool(q['terms']),answers=[a[q['id']] for a in answers]) for q in sorted(qs,key=lambda q:q['id'])])
 old=batch([{k:q[k] for k in ['id','text','answers','expected','terms']} for q in load('../taskF3/逐题.json')])
 normal=[q for q in new if not q['attachment']]
 groups={'新题':normal,'词表命中':[q for q in normal if q['terms']],'未命中':[q for q in normal if not q['terms']],'附件':[q for q in new if q['attachment']],'F2':old[32:],'F3':old[:32]}
 write('逐题.json',new+old);write('语言.json',{k:summary(v) for k,v in groups.items()})
 write('确认草稿.json',[dict(id=q['id'],original=q['text'],local=q['methods'][2]['card'],model=q['methods'][3]['card'],issues=[q['methods'][i]['reason'] for i in (2,3)],state=q['route']) for q in new])
 for v in summary(normal):print(*v.values())
 for q in normal:
    if not q['methods'][3]['passed'] and q['expected']!='ASK' or q['methods'][2]['grades'] and q['expected']=='ASK':print(q['id'],q['text'],q['answers'],q['methods'][3]['reason'])
