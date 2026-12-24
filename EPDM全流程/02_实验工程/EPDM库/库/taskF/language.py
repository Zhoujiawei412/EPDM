from make import *
import re,operator,subprocess,sys
sys.path.insert(0,str(D.parent))
from taskD.parser import parse_request
from collections import Counter
inp=load(P/'输入.json');design=load(P/'设计键.json');g=load(P/'GPT会话原答.json');terms=load(P/'glossary.json')
assert all(sha(P/k)==v for k,v in load(P/'预评分指纹.json').items())
def card(s,rows,t=''):
 rules=[]
 for m,o,v,u,*up in rows:
    rules.append({**snap['fields'],'metric':met[m],'op':o,'value':v,'unit':u,'upper':up[0] if up else ''})
 return dict(text=t,scene=scene[s],grade='',mode='混合',questions=[],rules=rules)
def decode(line,t):
 s,*rs=line.split()
 items=[]
 for z in rs:
    q=re.fullmatch(r'([SRLT])(>=|<=|>|<)([0-9.e+-]+)(MPa|kPa|Ω·cm|Ω·m|%)?',z)
    if q:items.append([*q.groups()[:3],q[4] or '1'])
    else:
        m,l,h,u=re.fullmatch(r'([SLRT])\[(\d+),(\d+)\](%)',z).groups()
        items.append([m,'区间',l,u,h])
 return card(s,items,t)
def sig(c):
 def item(t):
    u=t['unit'];f={'kPa':N('.001'),'Ω·m':N(100)}.get(u,N(1))
    return (t['metric'],t['kind'],t['op'],N(t['value'] or 0)*f,N(t['upper'] or 0)*f,{'kPa':'MPa','Ω·m':'Ω·cm'}.get(u,u),*(t[k] for k in ('temp','ml','condition','layer','hours','ageC','pressure')))
 return (c['scene'],c['grade'],sorted(map(item,c['rules'])))
def verdict(v,rule):
 m,op,b,_,*h=rule
 if v=='?':return 'U'
 a=N(v);b=N(b)
 if op=='区间':ok=b<=a<=N(h[0])
 else:ok={'>':operator.gt,'>=':operator.ge,'<':operator.lt,'<=':operator.le}[op](a,b)
 return 'Y' if ok else 'N'
def state(vals,spec):
 a=[verdict(x,r) for x,r in zip(vals,spec)]
 return 'N' if 'N' in a else 'U' if 'U' in a else 'Y'
def run(items):
 return json.loads(subprocess.check_output(['node','engine.cjs'],cwd=P,input=json.dumps(items).encode()))
if __name__=='__main__':
    items=[];plans=[]
    for i,(n,style) in enumerate(design['order']):
     k=design['key'][n-1]
     plans.append((style,inp['texts'][i],k['src'],k['spec'],g['cards'][i]))
    for t,ans,(src,*spec) in zip(load(P/'迁移题.json'),load(P/'GPT迁移原答.json'),load(P/'transfer.json'),strict=True):
     plans.append(('迁移',t,src,spec,ans))
    for style,t,s,spec,ans in plans:
     ref=card(s,spec);gold=sorted(k for k,z in data[s].items() if state([z['values'][met[r[0]]] for r in spec],spec)=='Y')
     expanded=t
     for k,w in terms.items():expanded=expanded.replace(k,w)
     for name,c in [('D2',parse_request(t)['card']),('词表+D2',parse_request(expanded)['card']),('会话GPT',decode(ans,t))]:
        items.append(dict(style=style,text=t,model=name,card=c,gold=gold,ref=ref,exact=sig(c)==sig(ref),sceneOK=c['scene']==ref['scene']))
    for x,y in zip(items,run(items),strict=True):
     x.update(y)
     x.update(setOK=x['gold']==x['out'],miss=sorted(set(x['gold'])-set(x['out'])),false=sorted(set(x['out'])-set(x['gold'])))
    save('解析逐句.json',items)
    summary=[]
    for style in ['标准','口语','迁移']:
     for m in ['D2','词表+D2','会话GPT']:
        r=[v for v in items if v['model']==m and v['style']==style]
        summary.append(dict(style=style,method=m,n=len(r),exact=sum(t['exact'] for t in r),sets=sum(t['setOK'] for t in r),scene=sum(t['sceneOK'] for t in r),miss=sum(len(t['miss']) for t in r),false=sum(len(t['false']) for t in r),need=sum(len(t['gold']) for t in r),out=sum(len(t['out']) for t in r)))
    blind=[]
    for (j,pair,b,vals),spec,answers in zip(inp['tables'],design['key'],g['tables'],strict=True):
     s=spec['src'];names=spec['names']
     mask=[data[s][name]['ids'][met[m]] for name,v in zip(names,vals) for m,z in zip(pair,v) if z=='?']
     blind.append(dict(card=card(s,spec['spec']),hide=mask,names=names,gold=''.join(state(v,spec['spec']) for v in vals),GPT=answers))
    for row,x in zip(blind,run(blind),strict=True):
     row['C2']=''.join(x['status'][n] for n in row['names'])
     assert len(row['GPT'])==len(row['C2'])
    counts={m:dict(Counter(a+b for row in blind for a,b in zip(row['gold'],row[m]))) for m in ('GPT','C2')}
    save('匿名逐表.json',blind);save('语言汇总.json',dict(summary=summary,confusion=counts))
    for r in summary:print(*r.values())
    print(counts)
    
