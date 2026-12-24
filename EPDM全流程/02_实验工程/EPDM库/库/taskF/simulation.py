from make import *
import numpy as np,subprocess
qset=[t for t in load(E/'分组需求与参考答案.json') if t['split']=='测试']
profiles=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('../taskD/engine.js').profiles))"],cwd=P))
policies=['随机','上界优先','少缺项优先','仅少缺项','仅下界']
modes=['10%','30%','50%','70%','低值偏缺','整维','整来源']
R=200
def simulate(q,seed):
    src=q['source'];samples=data[src];names=list(samples)
    profile=profiles[scene[src]]
    columns=[t[0] for t in profile];n=len(names)
    obs=np.array([[float(g['values'][m]) for m in columns] for g in samples.values()])
    wt=np.array([t[1] for t in profile],float);wt/=wt.sum()
    u=np.empty_like(obs)
    for j,(_,w,a,b,*rest) in enumerate(profile):
        v=obs[:,j]
        if rest==['log']:v=np.log10(v)
        u[:,j]=np.clip((b-v if rest==['min'] else v-a)/(b-a),0,1)
    hard=np.zeros_like(u,bool);fail=hard.copy()
    for rule in q['card']['rules']:
        j=columns.index(rule['metric']);hard[:,j]=True
        test={'>':np.greater,'<':np.less,'>=':np.greater_equal,'<=':np.less_equal}[rule['op']]
        fail[:,j]|=~test(obs[:,j],float(rule['value']))
    valid=~fail.any(1)
    assert set(np.array(names)[valid])==set(q['truth']['满足'])
    trueScores=np.where(valid,u@wt,-np.inf)
    rng=np.random.default_rng(seed)
    draws=rng.random((R,*u.shape))
    ties=rng.random((R,n))
    cellOrder=rng.random((3,R,*u.shape))
    stepRows=np.arange(R)
    raw=[]
    for m in modes:
        if m.endswith('%'):mask=draws<int(m[:-1])/100
        elif m=='整来源':mask=np.ones_like(draws,bool)
        elif m=='低值偏缺':mask=draws<np.where(u<.5,.7,.3)
        else:
            mask=np.zeros_like(draws,bool);mask[:,:,np.where(hard[0])[0][0]]=True
        for policy in policies:
            hidden=mask.copy();cost=np.zeros(R,int)
            for b in range(4):
                unresolved=hidden&hard
                ruled=((~hidden)&fail).any(2)
                yes=(~ruled)&(~unresolved.any(2))
                live=~ruled
                assert not (yes&~valid).any()
                lower=((~hidden)*u)@wt
                upper=lower+hidden@wt
                best=np.where(yes,lower,-np.inf).argmax(1)
                rival=np.where(live,upper,-np.inf);rival[stepRows,best]=-np.inf
                cert=yes.any(1)&(lower[stepRows,best]>rival.max(1)+1e-10)
                wrong=cert&(best!=trueScores.argmax())
                assert not wrong.any()
                loose=live
                raw.append(np.stack([yes.sum(1),yes.any(1),cost.copy(),cert,wrong,loose.sum(1),(loose&~valid).sum(1),(loose&~yes).sum(1),hidden.sum((1,2))],1))
                if b==3:break
                count=unresolved.sum(2)
                eligible=(count>0)&live
                if policy=='随机':priority=cellOrder[b].max(2)
                elif policy=='上界优先':priority=upper+ties*1e-11
                elif policy=='仅少缺项':priority=-2*count+ties
                elif policy=='仅下界':priority=lower+ties*1e-11
                else:priority=-2*count+lower+ties*1e-11
                pick=np.where(eligible,priority,-np.inf).argmax(1)
                allowed=eligible.any(1)
                col=np.where(unresolved[stepRows,pick],cellOrder[b,stepRows,pick],-np.inf).argmax(1)
                hidden[stepRows[allowed],pick[allowed],col[allowed]]=False
                cost+=allowed
    return np.array(raw).reshape(len(modes),len(policies),4,R,9),int(valid.sum())
def summary(a,den):
    hit,covered,cost,cert,err,out,bad,missing,cells=map(int,a.sum((0,1)))
    return dict(hit=hit,need=den*R,recall=hit/(den*R) if den else None,covered=covered,queries=a.shape[0]*R,cost=cost,cert=cert,wrong=err,loose=out,bad=bad,unproved=missing,hidden=cells)
def main():
    results=[simulate(q,20261215+i) for i,q in enumerate(qset)]
    x=np.stack([v[0] for v in results]);den=np.array([v[1] for v in results])
    np.savez_compressed(P/'配对原始结果.npz',runs=x,den=den,scenarios=modes,policies=policies,keys=[q['code'] for q in qset],cols='hit covered cost certified wrong unchecked violated unsupported hidden'.split())
    def report(idx):
        return {m:{p:[summary(x[idx,i,j,b],int(den[idx].sum())) for b in range(4)] for j,p in enumerate(policies)} for i,m in enumerate(modes)}
    totals=report(list(range(len(qset))))
    scenes={s:report([j for j,q in enumerate(qset) if q['source']==s]) for s in scene}
    diff=x[:,2,2,1,:,0]-x[:,2,0,1,:,0]
    contrasts=[]
    for i,q in enumerate(qset):
        contrasts.append(dict(code=q['code'],scene=q['source'],n=int(den[i]),gain=float(diff[i].mean()),hits=x[i,2,:,1,:,0].sum(1).tolist()))
    save('补证汇总.json',dict(R=R,all=totals,scenes=scenes,paired=contrasts))
    for m in modes:print(m,[[v['hit'],v['cost'],v['cert']] for v in [totals[m][p][1] for p in policies]])
    print(totals['50%'][policies[0]][0],diff.mean(1))
if __name__=='__main__':main()
