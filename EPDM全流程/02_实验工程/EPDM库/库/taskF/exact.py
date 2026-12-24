"""One-step expectation under iid masks, enumerating only a single sample at a time."""
from make import *
from itertools import product
import operator
from math import isclose
def single(q,p):
    rules=q['card']['rules'];names=list(data[q['source']])
    states=[]
    for g in names:
        obs=data[q['source']][g]['values']
        meets=[{'>':operator.gt,'>=':operator.ge,'<':operator.lt,'<=':operator.le}[t['op']](N(obs[t['metric']]),N(t['value'])) for t in rules]
        assert all(meets)==(g in q['truth']['满足'])
        one=anyopen=0.
        for hidden in product([0,1],repeat=len(rules)):
            k=sum(hidden)
            if k and all(ok or h for ok,h in zip(meets,hidden)):
                prob=p**k*(1-p)**(len(rules)-k)
                if k==1:one+=prob
                anyopen+=prob
        states.append((all(meets),one,anyopen))
    def expected(mode):
        inc=0
        for i,(valid,one,_) in enumerate(states):
            if not valid:continue
            dist=[1.]
            for j,s in enumerate(states):
                if j==i:continue
                t=s[mode];new=[0.]*(len(dist)+1)
                for n,v in enumerate(dist):
                    new[n]+=v*(1-t);new[n+1]+=v*t
                dist=new
            assert isclose(sum(dist),1)
            inc+=one*sum(v/(n+1) for n,v in enumerate(dist))
        return inc
    f=sum(t[0] for t in states);b=f*(1-p)**len(rules)
    a,c=expected(2),expected(1)
    assert c+1e-12>=a and b+c<=f+1e-12
    if len(rules)==1:assert isclose(a,c)
    return dict(code=q['code'],scene=q['source'],need=f,base=b,random=b+a,fewest=b+c)
qs=[q for q in load(E/'分组需求与参考答案.json') if q['split']=='测试']
out={}
for p in [.1,.3,.5,.7]:
 rows=[single(q,p) for q in qs]
 def group(rs):
    return {k:sum(v[k] for v in rs)/sum(v['need'] for v in rs) for k in ['base','random','fewest']}
 out[str(p)]=dict(rows=rows,total=group(rows),by={s:group([r for r in rows if r['scene']==s]) for s in scene})
 print(p,out[str(p)]['total'])
save('单步精确期望.json',out)
