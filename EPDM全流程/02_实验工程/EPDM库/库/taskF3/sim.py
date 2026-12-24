from freeze import *
import numpy as np,csv
def read(n):return json.loads((P/n).read_text(encoding='utf-8-sig'))
docs=['M','P','C','Z','E','S1','S2']
items=read('../taskF2/文献实验设计.json')['items']
modes=['随机','最多补项','预计恢复','来源均衡','首位竞争']
r=read('获取记录.json')+read('补访.json')
secs=np.array([sum(s['seconds'] for s in r if s['doc'] in [k,k+'2'] and (s['doc']==k or k in ['M','P'])) for k in docs])
N=200;idx=np.arange(N);rng=np.random.default_rng(23334)
ids=sorted({f[0] for *_,fs in items for f in fs})
mask=rng.random((N,len(ids)))<.5;access=rng.random((N,7));tie=rng.random((7,N,7))
rows=[];raw=[]
def experiment(drop,scenario,budgets,ablation=False):
 data=[x for x in items if x[1]!=drop];n=len(data)
 I=np.array([docs.index(s) for q,s,g,f in data]);U=np.eye(7)[I]
 scores=np.array([f[0][3] for q,s,g,f in data])
 Q=np.array([q for q,s,g,f in data]);groups=[np.flatnonzero(Q==q) for q in sorted(set(Q))]
 H=np.zeros((N,n,2),bool);fail=np.zeros((n,2),bool)
 for j,(_,_,_,fs) in enumerate(data):
    for k,(key,m,ok,v) in enumerate(fs):H[:,j,k]=mask[:,ids.index(key)];fail[j,k]=not ok
 good=~(fail&~H).any(2);feas=~fail.any(1);den=feas@U
 base=good&~H.any(2);todo=good&~base;count=H.sum(2)
 winners=[];risk=np.zeros_like(good)
 for ix in groups:
    a=ix[feas[ix]]
    if len(a):
        best=a[scores[a]==scores[a].max()]
        if len(best)==1:winners.append((best[0],ix))
    floor=np.where(base[:,ix],scores[ix],-np.inf).max(1)
    risk[:,ix]=todo[:,ix]&(H[:,ix,0]|(scores[ix]>=floor[:,None]))
 assert drop or (feas.sum()==60 and len(winners)==16)
 cost=secs if scenario=='机器秒' else np.array([1,1,1,4,1,1,1])
 prob=np.ones(7) if scenario=='全可得' else np.array([.9,.9,.9,.5,.9,.9,.9])
 if scenario=='实访':prob=np.array([0,1,1,0,1,1,1])
 useful=todo@U>0
 gain=(todo*.5**count)@U
 priority=[np.zeros_like(gain),(todo*count)@U,gain*prob/cost,gain*prob/cost/np.maximum(U.sum(0),1),(risk*(1-.5**count))@U*prob/cost]
 labels=modes
 if ablation:
    labels=['仅预计恢复数','仅成功率加权','仅成本加权','二者联合']
    priority=[gain,gain*prob,gain/cost,gain*prob/cost]
 for budget in budgets:
    for name,pr in zip(labels,priority):
        opened=np.zeros((N,7),bool);spent=np.zeros(N)
        for step in range(7):
            avail=useful&~opened&(spent[:,None]+cost<=budget+1e-8)
            use=avail.any(1)
            if not use.any():break
            pick=np.where(avail,pr+tie[step]*1e-9,-np.inf).argmax(1)
            opened[idx[use],pick[use]]=True;spent+=cost[pick]*use
        ok=opened&(access<prob)
        restored=ok[:,I];yes=base|(feas&restored)
        assert not (yes&~feas).any() and max(spent)<=budget+1e-7
        possible=np.where(restored,feas,good)
        upper=np.where(H[:,:,0]&~restored,np.inf,scores)
        cert=np.zeros(N,int)
        for j,ix in winners:cert+=yes[:,j]&((possible[:,ix]&(upper[:,ix]>=scores[j])).sum(1)==1)
        macro=((yes@U)[:,den>0]/den[den>0]).mean(1)
        if scenario=='全可得' and budget==10:assert (yes==feas).all() and min(cert)==len(winners)
        val=np.stack([yes.sum(1)/feas.sum(),macro,cert/len(winners),spent,opened.sum(1),ok.sum(1),yes.sum(1)-base.sum(1),*opened.T],1)
        if name==labels[0]:ref=val
        raw.append(val);d=val[:,0]-ref[:,0]
        rows.append(dict(scene=scenario,drop=drop,budget=budget,method=name,valid=int(feas.sum()),tops=len(winners),recall=val[:,0].mean()*100,macro=macro.mean()*100,cert=val[:,2].mean()*100,cost=spent.mean(),fail=int(opened.sum()-ok.sum()),attempt=int(opened.sum()),per10=10*val[:,6].sum()/max(1,opened.sum()),wins=int((d>0).sum()),ties=int((d==0).sum()),loss=int((d<0).sum()),delta=d.mean()*100))
if __name__=='__main__':
 for s in ['主实验','全可得','实访','机器秒']:experiment('',s,[0,3,8,15,30,45] if s=='机器秒' else range(11))
 for doc in docs:experiment(doc,'主实验',[3])
 save('策略.json',rows)
 np.savez_compressed(P/'配对.npz',values=raw,mask=mask,access=access,seconds=secs)
 with (P/'策略.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
 print(secs)
 for t in rows:
    if t['budget']==3 and t['scene']=='主实验' and (not t['drop'] or t['drop']=='E'):print(t['drop'],t['method'],*[round(t[k],2) for k in ['recall','macro','cert','delta','fail','attempt']])

