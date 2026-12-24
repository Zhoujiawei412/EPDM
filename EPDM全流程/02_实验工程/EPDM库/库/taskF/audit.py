from make import *
import numpy as np
def audit():
 tests=[]
 def check(label,t):
    if not t:raise AssertionError(label)
    tests.append(label)
 x=load(P/'语言汇总.json')
 t=load(P/'解析逐句.json')
 d=load(P/'补证汇总.json')
 a=np.load(P/'配对原始结果.npz')
 runs=a['runs'];n=a['den'];den=n[:,None,None,None,None]
 check('输入与初次作答未改',all(sha(P/k)==v for k,v in load(P/'预评分指纹.json').items()))
 check('D2引擎一致',sha(D/'engine.js')==snap['engine'])
 check('来源与原值对应',all(N(z['values'][m])==N(snap['evidence'][i]['标准值']) for s in data.values() for z in s.values() for m,i in z['ids'].items()))
 check('问句数和各臂完整',len(t)==108 and all(v['n']==12 for v in x['summary']))
 check('确认口语和标准题门槛一一配对',all(sum(n==i for n,k in load(P/'设计键.json')['order'])==2 for i in range(1,13)))
 check('匿名题仅记录可见证据',sum(x['confusion']['C2'].values())==64)
 check('每个原始掩码预算零时结果一致',np.all(runs[:,:,:,0]==runs[:,:,0:1,0]))
 check('有效样本总量',n.sum()==23 and runs.shape==(12,7,5,4,200,9))
 check('召回计数不超过真值数量',np.all(runs[...,0]<=den))
 check('已确认集合单调',np.all(np.diff(runs[...,0],axis=3)>=0))
 check('每个核查最多恢复一条',np.all(-np.diff(runs[...,8],axis=3)==np.diff(runs[...,2],axis=3)))
 check('不超预算',np.all(runs[...,2]<=np.arange(4)[None,None,None,:,None]))
 check('认证必须有可行项',np.all(runs[...,3]<=runs[...,1]))
 check('本轮唯一首位证书无反例',not runs[...,4].any())
 check('不核验直接放行的数量可分解',np.all(runs[...,5]==runs[...,7]+runs[...,0]))
 check('主比较实际单元数相同',len({r[1]['cost'] for r in d['all']['50%'].values()})==1)
 check('逐场景计数对账',all(sum(d['scenes'][s][k][m][b]['hit'] for s in scene)==d['all'][k][m][b]['hit'] for k in a['scenarios'] for m in a['policies'] for b in range(4)))
 check('主比较净增量',sum(v['hits'][2]-v['hits'][0] for v in d['paired'])==176)
 check('手写迁移题单列',sum(r['style']=='迁移' for r in load(P/'事后路由.json'))==12)
 save('验收.json',tests)
 print('PASS',len(tests))
if __name__=='__main__':audit()
