from candidate import *
from sim import np,docs
import platform
d=read('策略.json');npz=np.load(P/'配对.npz');raw=npz['values']
assert raw.shape==(230,200,14)
for v,a in zip(d,raw):
 assert (a[:,:3]>=0).all() and (a[:,:3]<=1).all() and max(a[:,3])<=v['budget']+1e-7
 assert np.allclose(a[:,:3].mean(0)*100,[v['recall'],v['macro'],v['cert']])
 assert v['attempt']==a[:,7:].sum() and v['fail']==(a[:,4]-a[:,5]).sum()
 if v['drop']:assert not a[:,7+docs.index(v['drop'])].any()
 if v['budget']==0:assert abs(v['recall']-29.4083333333)<1e-6
 if v['scene']=='主实验' and v['budget']==3:assert not a[:,10].any()
 if v['scene']=='实访':assert np.array_equal(a[:,4]-a[:,5],a[:,7]+a[:,10])
q=read('逐题.json');r=read('事后回归.json')
assert len(q)==len(r)==56
assert all(not v['grades'] for t in q for v in t['methods'] if v['reason'])
assert all('grades' not in v for t,v in zip(q,r) if t['expected']=='ASK')
assert all(len(v['grades'])==2 for v in r if v['id']=='F12')
assert next(v for v in r if v['id']=='F01')['card']['rules'][0]['value']=='1e15'
assert all(t['n']==t['a']==8 for t in read('语言.json')['命中'])
assert all(t['answers'][0]=='ASK' and t['answers'][1]=='ASK' for t in q[:32] if t['expected']=='ASK')
assert all(normalize(x)==y for x,y in [('10¹⁵','1e15'),('6×10⁻⁴','6e-4'),('10^−3','1e-3'),('二选一或任选','二选一或任选')])
checks=['潜油泵电缆拉伸强度至少14 MPa','采煤机电缆体积电阻率大于3.2×10¹⁵ Ω·cm','充电电缆损耗角正切不高于5×10⁻⁴','充电电缆体积电阻率至少1.7e14 Ω·m','采煤机电缆拉伸强度高于10 MPa，同时低于9 MPa','充电电缆拉伸强度至少15 MPa，另要求耐磨合格','潜油泵电缆拉伸强度至少14 MPa，断裂伸长率至少310','采煤机电缆拉伸强度超过8 MPa或者伸长率高于300%','潜油泵电缆体积电阻率至少8e15 Ω·cm，另一要求至少9e15','采煤机电缆拉伸强度至少10 MPa，客户还要求耐臭氧']
extra=evaluate(checks)
for i,v in enumerate(extra):v.update(shouldAsk=i>=4,passed=bool(v['questions'])==(i>=4))
save('边界探针.json',extra);print([(v['original'],v.get('grades')) for v in extra if not v['passed']])
sources=read('获取记录.json')+read('补访.json')
for s in sources:
 if s.get('pages'):assert sha(s['doc']+'.pdf')==s['sha']
for v in read('../taskF2/本地核读记录.json'):
 if v['doc'] in ['C','E','P','S1','S2']:assert v['sha256']==sha(('P2' if v['doc']=='P' else v['doc'])+'.pdf')
files=['../taskF2/文献实验设计.json','../taskF2/新题逐项.json','../taskD/compiler.cjs','../taskD/D2快照.json','../taskD/engine.js','../taskF/engine.cjs','../taskF/language.py','../taskF2/language_check.py','../taskF/glossary.json']+[f.name for f in P.iterdir() if f.suffix in ['.py','.npz','.json','.cjs','.csv'] and f.name!='验收.json']
save('验收.json',dict(python=platform.python_version(),numpy=np.__version__,seed=23334,pairs=200,configs=len(d),checks=len(extra),passed=sum(v['passed'] for v in extra),files={f:sha(f) for f in files}))
print('PASS',len(d),len(q))
