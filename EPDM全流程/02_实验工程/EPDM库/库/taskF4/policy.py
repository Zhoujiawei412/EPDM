from prepare import *
import numpy as np,csv,sys
sys.path.insert(0,str(R.parent/'taskF3'))
import sim as f
docs=f.docs;N=f.N;idx=f.idx
names=['静态恢复','静态竞争','动态竞争','预算背包','保留组合']
cost=np.array([1,1,1,4,1,1,1])
bits=(np.arange(128)[:,None]>>np.arange(7)&1).astype(bool)
visit=load('visits.json')['rows'][:7]
assert [v['doc'] for v in visit]==docs
records=[];runs=[]
def run(scene,drop='',budgets=range(11)):
 prob=np.array([.9,.9,.9,.5,.9,.9,.9]) if scene!='复访' else np.array([v['prior'] for v in visit])
 available=f.access<prob if scene!='复访' else np.tile([v['ok'] for v in visit],(N,1))
 data=[x for x in f.items if x[1] not in drop.split('+')]
 I=np.array([docs.index(s) for q,s,g,z in data]);U=np.eye(7)[I]
 scores=np.array([z[0][3] for q,s,g,z in data]);Q=np.array([q for q,s,g,z in data]);groups=[np.flatnonzero(Q==q) for q in sorted(set(Q))]
 H=np.zeros((N,len(I),2),bool);fail=np.zeros((len(I),2),bool)
 for j,(_,_,_,fs) in enumerate(data):
    for k,(key,m,ok,v) in enumerate(fs):H[:,j,k]=f.mask[:,f.ids.index(key)];fail[j,k]=not ok
 good=~(fail&~H).any(2);feas=~fail.any(1);den=feas@U
 base=good&~H.any(2);todo=good&~base;count=H.sum(2)
 winners=[]
 for ix in groups:
    a=ix[feas[ix]]
    if len(a):
        best=a[scores[a]==scores[a].max()]
        if len(best)==1:winners.append((best[0],ix))
 useful=todo@U>0
 gain=(todo*.5**count)@U*prob
 def risk(yes):
    # Only cross-source problems can affect another unvisited document.
    threat=todo.copy()
    for ix in groups:
        floor=np.where(yes[:,ix],scores[ix],-np.inf).max(1)
        threat[:,ix]&=H[:,ix,0]|(scores[ix]>=floor[:,None])
    return ((threat*(1-.5**count))@U)*prob/cost
 static=risk(base)
 # Maximize expected yield. Prefer cheaper solutions on ties, random tie after that.
 utilities=gain@bits.T-(bits@cost)*1e-7+(f.tie[0]@bits.T)*1e-10
 prev=np.zeros((N,7),bool);prior=np.zeros(N);prevhit=np.zeros(N)
 for b in budgets:
    for p,name in enumerate(names):
        opened=np.zeros((N,7),bool) if p!=4 else prev.copy()
        if p==3:
            opened=bits[np.where((bits@cost)<=b,utilities,-np.inf).argmax(1)]
            assert not (opened&~useful).any()
            curr=(opened*gain).sum(1)
            assert (curr+1e-8>=prior).all()
            prior=curr
        else:
            for step in range(7):
                allow=useful&~opened&((opened@cost)[:,None]+cost<=b)
                use=allow.any(1)
                if not use.any():break
                pr=gain/cost if p in [0,4] else static
                if p==2 and step:pr=risk(base|((opened&available)[:,I]&feas))
                pick=np.where(allow,pr+f.tie[step]*1e-9,-np.inf).argmax(1)
                opened[idx[use],pick[use]]=True
        success=opened&available;rest=success[:,I];yes=base|(rest&feas)
        assert not (yes&~feas).any() and max(opened@cost)<=b
        if p==4:
            assert not (prev&~opened).any() and (yes.sum(1)>=prevhit).all()
            prev=opened;prevhit=yes.sum(1)
        if p==1:staticpick=opened
        possible=np.where(rest,feas,good);upper=np.where(H[:,:,0]&~rest,np.inf,scores)
        cert=np.zeros(N,int)
        for j,ix in winners:cert+=yes[:,j]&((possible[:,ix]&(upper[:,ix]>=scores[j])).sum(1)==1)
        macro=((yes@U)[:,den>0]/den[den>0]).mean(1)
        a=np.stack([yes.sum(1)/feas.sum(),macro,cert/len(winners),opened@cost,opened.sum(1),success.sum(1),(opened*gain).sum(1),*opened.T],1)
        if p==0:ref=a
        if p==1:comp=a
        target=comp if p==2 else ref
        diff=a[:,0]-target[:,0];dc=a[:,2]-target[:,2]
        if scene=='主实验' and not drop and p in [0,1]:
            source=old[b*5+(2 if p==0 else 4)]
            assert np.allclose(source[:,:6],a[:,:6]) and np.array_equal(source[:,7:],a[:,7:])
        runs.append(a)
        records.append(dict(scene=scene,drop=drop,budget=b,method=name,valid=int(feas.sum()),tops=len(winners),recall=a[:,0].mean()*100,macro=macro.mean()*100,cert=a[:,2].mean()*100,used=a[:,3].mean(),fail=int(opened.sum()-success.sum()),attempt=int(opened.sum()),expected=a[:,6].mean(),ref=names[1 if p==2 else 0],delta=100*diff.mean(),certdelta=100*dc.mean(),changed=int(np.any(a[:,7:]!=target[:,7:],axis=1).sum()),win=int((diff>0).sum()),tie=int((diff==0).sum()),loss=int((diff<0).sum())))
if __name__=='__main__':
 old=np.load(R/'../taskF3/配对.npz')['values']
 for k in ['主实验','复访']:run(k)
 for k in ['M','P','C','Z','E','S1+S2']:run('主实验',k,range(11))
 write('动态策略.json',records);np.savez_compressed(R/'动态配对.npz',a=runs)
 with (R/'动态策略.csv').open('w',encoding='utf-8-sig',newline='') as h:
    w=csv.DictWriter(h,fieldnames=records[0]);w.writeheader();w.writerows(records)
 for v in records:
    if not v['drop'] and v['budget'] in [5,7] and v['scene']=='主实验':print(v['budget'],v['method'],*[round(v[k],3) for k in ['recall','macro','cert','used','delta','certdelta','changed']])
