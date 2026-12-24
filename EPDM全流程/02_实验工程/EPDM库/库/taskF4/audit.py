from prepare import *
import numpy as np,platform,re
for f,h in load('lock.json').items():assert sha(f)==h
a=np.load(R/'动态配对.npz')['a'];data=load('动态策略.json')
assert a.shape==(440,200,14) and len(data)==440
for t,v in zip(data,a):
 assert np.allclose(v[:,:3].mean(0)*100,[t['recall'],t['macro'],t['cert']])
 assert v[:,3].max()<=t['budget'] and np.all(v[:,7:]@[1,1,1,4,1,1,1]==v[:,3])
 assert t['fail']==int((v[:,4]-v[:,5]).sum()) and t['win']+t['tie']+t['loss']==200
 if t['scene']=='复访':assert np.all(v[:,7:]@[0,0,1,0,1,1,1]==v[:,5])
 if t['drop']:
    for k in t['drop'].split('+'):assert not v[:,7+['M','P','C','Z','E','S1','S2'].index(k)].any()
x=a.reshape(8,11,5,200,14)
assert (np.diff(x[:,:,4,:,0],axis=1)>=0).all()
assert np.all(x[:,:,3,:,6,None]+1e-6>=x[:,:,:,:,6].transpose(0,1,3,2))
q=load('逐题.json')
assert len(q)==len(load('补丁回归.json'))==96
assert len(load('D2验收.json')['checks'])==62
assert all(not v['grades'] for t in q for v in t['methods'] if not v['ok'])
assert all(t['answers']==['ASK','ASK'] for t in q[:40] if t['expected']=='ASK')
assert [r['passed'] for r in load('语言.json')['新题']]==[5,6,7,19,19]
assert len([t for t in q[:40] if t['route']=='待确认'])==7
assert all(t['methods'][2]['passed'] and t['methods'][3]['passed'] for t in q[:40] if t['route']=='待确认')
assert sha('terminal.html.txt')==load('visits.json')['rows'][-1]['sha']
for f in R.glob('*.md'):
 for s in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8-sig')):
    if not s.startswith('http') and s!='验收.json':assert (R/s).exists(),s
files=[f.name for f in R.iterdir() if f.is_file() and f.name!='验收.json']+['../taskD/engine.js','../taskD/verify2.cjs','../research/terminal.py','../research/results/terminal.csv','../taskF3/sim.py','../taskF2/文献实验设计.json','../taskF2/附件数据.json','../taskF/language.py','../taskF/engine.cjs']
write('验收.json',dict(python=platform.python_version(),numpy=np.__version__,seed=23334,config=len(a),pairs=200,questions=len(q),D2=62,files={n:sha(n) for n in files}))
print('PASS 96 questions, 440 x 200 simulations')
