from reference import *
from collections import Counter
from statistics import mean
from math import isclose
qs=load(P/'输入.json')
vs=load(P/'执行.json')['all']
ref=load(P/'独立证据表.json')
test=[(q,v) for q,v in zip(qs,vs) if q['split']=='测试']
def pct(n,k):return n/k if k else None
def events(t,out):
 good,bad=set(t['满足']),set(t['违反'])
 pred=set(out)
 return dict(hit=len(pred&good),bad=len(pred&bad),unknown=len(pred-good-bad),miss=len(good-pred),n=len(pred),need=len(good),covered=int(bool(pred)),empty=int(not good),reject=int(not good and not pred),first=next((i for i,g in enumerate(out,1) if g in good),None))
def summary(rows,k=3):
 n=len(rows);a=Counter()
 for x in rows:a.update({s:v for s,v in x.items() if s!='first'})
 h,b,m=a['hit'],a['bad'],a['miss']
 return dict(a,questions=n,precision=pct(h,a['n']),slots=pct(h,n*k),risk=pct(b,b+h),recall=pct(h,h+m),coverage=pct(a['covered'],n),firstMean=mean(t['first'] for t in rows if t['first']) if h else None,firstMiss=sum(not x['first'] and x['need']>0 for x in rows))
methods=list(test[0][1]['ranks'])
def ranking(rows):
 return {name:[summary([events(q['truth'],v['ranks'][name][:k]) for q,v in rows],k) for k in range(1,10)] for name in methods}
curves=ranking(test)
paired=ranking([(q,v) for q,v in test if q['truth']['满足']])
scenes={sc[s]:ranking([(q,v) for q,v in test if q['source']==s]) for s in sc}
def signature(t):
 unit=t['unit'];a={'kPa':N('.001'),'Pa':N('.000001'),'Ω·m':N(100)}.get(unit,N(1))
 u={'kPa':'MPa','Pa':'MPa','Ω·m':'Ω·cm'}.get(unit,unit)
 def number(x):return N(x)*a if x else None
 return (t['metric'],t['op'],number(t['value']),number(t['upper']),u,t['kind'],t['layer'],t['ml'],t['temp'],t['pressure'],t['hours'],t['ageC'],t['condition'])
def fields(c,hard=False):
 items=[('scene',c['scene']),('grade',c['grade'])]
 for r in c['rules']:
    if not hard or r['kind']=='必须':items.append(signature(r))
 return Counter(items)
details=[]
for q,v in zip(qs,vs):
 for c,x in zip(q['parsed'],v['parsed']):
    g=q['card'];a=fields(g);b=fields(c)
    actual=fields(c,True);gold=fields(g,True)
    clauses=[v for v in gold.elements() if len(v)>2]
    found=[v for v in actual.elements() if len(v)>2]
    dr=unit=miss=0
    for t in clauses:
        j=next((i for i,k in enumerate(found) if k[0]==t[0]),None)
        if j is None:miss+=1;continue
        k=found.pop(j);dr+=int(k[1]==t[1]);unit+=int(k[4]==t[4] and k[2:4]==t[2:4])
    clear=bool(c['questions'] or x.get('stop'))
    row=dict(code=q['code'],split=q['split'],text=c['text'],source=q['source'],hard=actual==gold,matched=sum((a&b).values()),pred=sum(b.values()),truth=sum(a.values()),total=len(clauses),missed=miss,direction=dr,conversion=unit,clarify=clear==q['clarify'],stop=x.get('stop'),reason=c['questions'])
    if q['split']!='挑战':
        rows=x.get('rows',[])
        result=events(q['truth'],x['out'])
        row.update(sets=result,exactSet=set(x['out'])==set(q['truth']['满足']),filterErr=set(v['base']['out'])!=set(q['truth']['满足']))
        cites=[(z['g'],i) for z in rows if z['g'] in x['out'] for i in z['ids']]
        valid={(grade,t['ids'][r['metric']]) for grade,t in ref[q['source']].items() for r in g['rules']}
        row['wrongCite']=len(set(cites)-valid);row['cites']=len(cites)
        row['missingCite']=len({(grade,i) for grade,i in valid if grade in x['out']}-set(cites))
    else:
        code=q['code'];rows=x.get('rows',[])
        if q['clarify']:ok=clear and not x['out']
        elif code=='X1':ok=bool(rows) and all('来源冲突' in z['states'] and set(z['ids'])=={'A2637','A2690'} for z in rows)
        elif code in ['X5','X9']:
            ok=all({z['g'] for z in rows if name in z['states']}==set(q['truth'][name]) for name in ['满足','违反'])
        else:ok=bool(rows) and not x['out'] and all('缺证据' in z['states'] for z in rows)
        row['challenge']=ok
    details.append(row)
def parseStats(rows):
 def tot(k):return sum(x[k] for x in rows)
 return dict(n=len(rows),exact=tot('hard'),miss=tot('missed'),num=tot('total'),direction=tot('direction'),conversion=tot('conversion'),clarify=tot('clarify'),tp=tot('matched'),pred=tot('pred'),gold=tot('truth'),F1=pct(2*tot('matched'),tot('pred')+tot('truth')))
def end(rows):
 return dict(**summary([x['sets'] for x in rows]),exactSet=sum(x['exactSet'] for x in rows),filterErr=sum(x['filterErr'] for x in rows),wrongCite=sum(x['wrongCite'] for x in rows),missingCite=sum(x['missingCite'] for x in rows),cites=sum(x['cites'] for x in rows))
endpoints={s:end([x for x in details if x['split']=='测试' and s in ['全部',x['source']]]) for s in ['全部','M','P','C']}
for row in endpoints.values():row.pop('slots',None)
mask={}
for name in ['单条','整维','整来源']:
 sub={}
 for method in ['strict','ignore']:
    events0=[];unsafe=0
    for q,v in test:
        x=v['mask'][name];out=x[method];events0.append(events(q['truth'],out));unsafe+=len(set(out)&set(x['missing']))
    sub[method]=summary(events0);sub[method].pop('slots');sub[method]['unsupported']=unsafe
 mask[name]=sub
obj=dict(parse={k:parseStats([t for t in details if t['split']==k]) for k in ['校准','测试','挑战']},end=endpoints,curves=curves,paired=paired,scenes=scenes,mask=mask,challenge=sum(t.get('challenge',False) for t in details))
save('逐题审阅.json',details);save('评价汇总.json',obj)
print(obj['parse'],obj['end']['全部'],obj['challenge'])
for m in methods:print(m,[curves[m][2][k] for k in ['hit','bad','miss','coverage','firstMean']],paired[m][2]['bad'])
for t in details:
 if not t['hard'] or t.get('challenge')==False:print(t['code'],t['text'])

