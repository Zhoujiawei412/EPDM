"""线性部分汇聚：在研究随机截距尺度的离散先验上精确混合后验。"""
import numpy as np


def features(rows):
    return np.array([[r["mooney"],r["enb"]] for r in rows],dtype=float)


def predict(train, candidates, target, hierarchical=False):
    train=[r for r in train if r.get(target) is not None]
    x=features(train)
    new=features(candidates)
    scale=x.std(axis=0)
    scale[scale==0]=1
    X=np.column_stack([np.ones(len(x)),(x-x.mean(axis=0))/scale])
    Z=np.column_stack([np.ones(len(new)),(new-x.mean(axis=0))/scale])
    y=np.asarray([r[target] for r in train])
    if target=='logrho':
        # y 已表示为 log10(ρ / Ω·cm)
        center=16.
        unit=1.
    else:
        center=10.
        unit=4.
    y=(y-center)/unit
    groups=sorted({r['study'] for r in train+candidates})
    if hierarchical:
        X=np.column_stack([X,[[float(r['study']==g) for g in groups] for r in train]])
        Z=np.column_stack([Z,[[float(r['study']==g) for g in groups] for r in candidates]])
    # 给定残差方差 v，截距、斜率和组偏移的先验方差为 100v、v、t²v。
    # v ~ InvGamma(2,1)。t 为组间/残差标准差之比，离散先验等概率。
    ratios=[.125,.25,.5,1,2,4] if hierarchical else [1.]
    rng=np.random.default_rng(20261208)
    weights=[]; components=[]
    for t in ratios:
        prior=np.array([100.,1.,1.]+([t*t]*len(groups) if hierarchical else []))
        precision=X.T@X+np.diag(1/prior)
        cov=np.linalg.inv(precision)
        beta=cov@X.T@y
        shape=2+len(y)/2
        rate=1+(y@y-beta@precision@beta)/2
        weights.append(-.5*(np.log(prior).sum()+np.linalg.slogdet(precision)[1])-shape*np.log(rate))
        components.append((Z@beta,rate/shape*(1+np.einsum('ij,jk,ik->i',Z,cov,Z)),2*shape))
    w=np.exp(weights-np.max(weights));w/=w.sum()
    reps=rng.multinomial(6000,w)
    # 各候选的边际后验预测，共用随机分位点降低名次的抽样抖动。
    sims=np.concatenate([mu[:,None]+np.sqrt(var[:,None])*rng.standard_t(df,size=k)
                         for (mu,var,df),k in zip(components,reps)],axis=1)*unit+center
    means=sum(p*mu for p,(mu,_,_) in zip(w,components))*unit+center
    return [(float(m),*map(float,np.quantile(s,[.05,.95]))) for m,s in zip(means,sims)]


def ridge(train,candidates,target):
    train=[r for r in train if r.get(target) is not None]
    x=features(train); y=np.array([r[target] for r in train])
    sd=x.std(axis=0);sd[sd==0]=1
    design=(x-x.mean(axis=0))/sd
    beta=np.linalg.solve(design.T@design+np.eye(2),design.T@(y-y.mean()))
    return y.mean()+(features(candidates)-x.mean(axis=0))/sd@beta

