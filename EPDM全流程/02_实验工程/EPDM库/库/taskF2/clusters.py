from evidence import *
import numpy as np,operator
from collections import Counter
docs=['M','P','C','Z','E','S1','S2']
rules=['随机','少缺项','最多补项','分层轮换']
modes=['30%','50%','70%','整簇']
reps=200
E=P.parent/'taskE'
def get(f):return json.loads(f.read_text(encoding='utf8'))
def prepare():
 # label, source, candidate, list of (shared key, dimension, actual pass), transparent ranking objective
 items=[];spec={}
 def add(q,doc,name,fields):
    items.append((q,doc,name,fields))
 for t in get(E/'分组需求与参考答案.json'):
    if t['split']!='测试':continue
    s=t['source'];q=t['code'];spec[q]=t['texts'][0]
    for g,z in get(E/'独立证据表.json')[s].items():
        fs=[]
        for r in t['card']['rules']:
            m=r['metric'];v=float(z['values'][m]);b=float(r['value'])
            ok={'>':operator.gt,'<':operator.lt,'>=':operator.ge,'<=':operator.le}[r['op']](v,b)
            fs.append((z['ids'][m],m,ok,v if r['op'].startswith('>') else -v))
        assert all(o[2] for o in fs)==(g in t['truth']['满足'])
        add(q,s,g,fs)
 for t,temp in enumerate([30,50,70]):
    for k,(el,th) in enumerate([(100,.17),(90,.18)]):
        q=f'Z{temp}-{k+1}';spec[q]=f'{temp} ℃，特征击穿场强 ≥{el} kV/mm，导热率 ≥{th} W/(m·K)'
        for j,(name,eb,lam,_,_) in enumerate(matrix):
            add(q,'Z',name,[(f'F2Z{8*j+t+1:02}','Eb',eb[t]>=el,eb[t]),(f'F2Z{8*j+t+4:02}','lambda',lam[t]>=th,lam[t])])
 for k,doc in [('0ac607','E'),('b1c5ce','S1'),('df6f5b','S2')]:
    obs=[snap['evidence'][i] for i in snap['ids'] if snap['evidence'][i]['来源'].startswith('PDF-'+k)]
    for g in sorted(set(o['牌号键'] for o in obs)):
        a={o['指标']:o for o in obs if o['牌号键']==g}
        for j,(m,n,cut,limit) in enumerate([('diene_wt','ethylene_wt',5,62),('ethylene_wt','diene_wt',55,9)]):
            q='G'+str(j+1);spec[q]=f'{m} ≥{cut}%，{n} ≤{limit}%'
            v=float(a[m]['标准值']);b=float(a[n]['标准值'])
            add(q,doc,g,[(a[m]['编号'],m,v>=cut,v),(a[n]['编号'],n,b<=limit,b)])
        if a['mooney_value']['测试温度']=='125℃':
            v=float(a['mooney_value']['标准值']);b=float(a['ethylene_wt']['标准值'])
            spec['G3']='ML(1+4)125 ℃ ≤45 MU，乙烯 ≥50%'
            add('G3',doc,g,[(a['mooney_value']['编号'],'mooney',v<=45,-v),(a['ethylene_wt']['编号'],'ethylene_wt',b>=50,b)])
 return items,spec
def main():
 items,spec=prepare()
 save('文献实验设计.json',dict(tasks=spec,items=items))
 qs=list(spec);ids=sorted(set(o[0] for *_,fs in items for o in fs));dims=sorted(set(o[1] for *_,fs in items for o in fs))
 n=len(items);a=len(qs);b=len(docs);dim=len(dims)
 I=np.array([docs.index(s) for _,s,_,_ in items]);Q=np.array([qs.index(q) for q,*_ in items])
 U=np.eye(b,dtype=int)[I];G=np.eye(a,dtype=int)[Q]
 cells=np.zeros((n,2),int);active=np.zeros((n,2),bool);fail=active.copy();cat=np.zeros((n,2),int)
 for j,(*_,fs) in enumerate(items):
    for h,(target,m,ok,v) in enumerate(fs):
        cells[j,h]=ids.index(target);active[j,h]=True;fail[j,h]=not ok;cat[j,h]=dims.index(m)
 feasible=~fail.any(1)
 # Unique best of first objective must have no other potentially feasible rival.
 scores=np.array([fs[0][3] for *_,fs in items]);top=np.zeros(n,bool)
 for i in range(a):
    loc=(Q==i)&feasible
    if loc.any():
        winners=loc&(scores==scores[loc].max())
        if winners.sum()==1:top|=winners
 costs=np.array([len(pages[s]) for s in docs]);N=np.arange(reps)
 records=[];raw=[];checks=[]
 for mi,mode in enumerate(modes):
    rng=np.random.default_rng(23333+mi)
    init=(rng.random((reps,len(ids)))[:,cells]<float(mode[:-1])/100)&active if mi!=3 else np.broadcast_to(active,(reps,n,2))
    tie=rng.random((8,reps,b));start=rng.integers(0,dim,size=reps)
    for expense,unit,cap in [('簇',np.ones(b,int),7),('页',costs,10),('Z不可得',np.ones(b,int),7)]:
        for budget in range(cap+1):
            for pi,policy in enumerate(rules):
                hidden=init.copy();spent=np.zeros(reps,int);cnt=spent.copy();attempts=spent.copy();pointer=start.copy();visited=np.zeros((reps,b),bool)
                for step in range(min(b,budget)):
                    unknown=hidden.sum(2)
                    valid=~(fail&~hidden).any(2)
                    todo=(unknown>0)&valid
                    eligible=(todo.astype(int)@U>0)&~visited&(spent[:,None]+unit<=budget)
                    if not eligible.any():break
                    priority=tie[step].copy()
                    if pi==1:priority+=2*((((unknown==1)&todo).astype(int)@U)>0)
                    if pi==2:priority+=2*((unknown*todo)@U)
                    if pi==3:
                        pref=(cat[None,:,:]-pointer[:,None,None])%dim
                        dd=np.where(hidden&todo[:,:,None],pref,dim).min(2)
                        distance=np.stack([dd[:,I==i].min(1) for i in range(b)],1)
                        priority-=distance*2
                    pick=np.where(eligible,priority,-np.inf).argmax(1)
                    use=eligible.any(1);visited[N[use],pick[use]]=True
                    spent+=unit[pick]*use;attempts+=use
                    if pi==3:pointer=(pointer+distance[N,pick]+1)%dim
                    ok=use&((pick!=3) if expense=='Z不可得' else True)
                    cnt+=ok
                    hidden&=~((pick[:,None]==I)&ok[:,None])[:,:,None]
                assert np.all(spent<=budget)
                good=~(fail&~hidden).any(2);yes=good&~hidden.any(2)
                assert not (yes&~feasible).any()
                seen=yes.astype(int)@G
                cert=np.zeros(reps,int)
                for j in np.where(top)[0]:
                    rivals=good[:,Q==Q[j]];rivalScores=np.where(hidden[:,Q==Q[j],0],np.inf,scores[Q==Q[j]])
                    cert+=yes[:,j]&(((rivalScores>=scores[j])&rivals).sum(1)==1)
                val=np.stack([yes.sum(1),cert,spent,cnt,attempts,(seen>0).sum(1),good.sum(1),(good&~feasible).sum(1),*[(yes[:,I==i]).sum(1) for i in range(b)]],axis=1)
                raw.append(val)
                total=val.sum(0).tolist()
                if budget==0:base=total
                row=dict(mode=mode,cost=expense,budget=budget,policy=policy,hit=total[0],den=int(feasible.sum()*reps),cert=total[1],possible=int(top.sum()*reps),used=total[2],success=total[3],attempt=total[4],coverage=total[5],queries=a*reps,loose=total[6],violations=total[7],bydoc=total[8:],gain=total[0]-base[0],certgain=total[1]-base[1])
                records.append(row)
 save('文献实验.json',dict(sources=docs,costs=costs.tolist(),n=n,q=a,fields=len(ids),reps=reps,valid=int(feasible.sum()),top=int(top.sum()),rows=records))
 np.savez_compressed(P/'文献配对.npz',runs=np.array(raw),columns=['hit','cert','used','success','attempt','coverage','loose','violations']+docs)
 print(n,a,len(ids),feasible.sum(),top.sum())
 for v in records:
    if v['mode']=='50%' and v['budget'] in [2] and v['cost']!='Z不可得':print(v['cost'],v['policy'],v['hit'],v['den'],v['gain'],v['certgain'],v['used'])
if __name__=='__main__':main()
