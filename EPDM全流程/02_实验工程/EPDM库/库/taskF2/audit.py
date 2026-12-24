from clusters import *
import hashlib,platform
def read(name):return json.loads((P/(name+'.json')).read_text(encoding='utf-8-sig'))
d=read('文献实验');r=d['rows'];a=np.load(P/'文献配对.npz')['runs']
assert a.shape==(432,200,15)
items,spec=prepare()
assert read('文献实验设计')==json.loads(json.dumps(dict(tasks=spec,items=items)))
den=np.array([sum(s==doc and all(o[2] for o in fs) for _,s,_,fs in items) for doc in docs])
assert den.sum()==60 and min(den)>0
cache={};out=[]
for t,v in zip(r,a):
 m,c,b,p=[t[k] for k in ('mode','cost','budget','policy')]
 assert v.sum(0).tolist()==[t[k] for k in 'hit cert used success attempt coverage loose violations'.split()]+t['bydoc']
 assert (v[:,8:]<=den).all() and (v[:,8:].sum(1)==v[:,0]).all() and max(v[:,2])<=b
 assert (v[:,6]-v[:,7]==60).all() and (v[:,1]<=16).all() and (v[:,1]<=v[:,5]).all()
 if b==0 and p=='随机':base=v
 if not b:assert np.array_equal(base,v)
 if b==(10 if c=='页' else 7) and c!='Z不可得':assert (v[:,:2]==[60,16]).all()
 if c=='Z不可得':assert (v[:,11]==base[:,11]).all()
 if p=='随机':ref=v
 delta=v[:,0]-ref[:,0]
 vals=[m,c,b,p,t['hit']/120,t['cert']/32,t['coverage']/42,(v[:,8:]/den).mean()*100,t['used']/200,t['attempt']-t['success'],10*t['gain']/max(t['success'],1),10*t['certgain']/max(t['attempt'],1),delta.mean()/0.6,int((delta>0).sum()),int((delta==0).sum()),int((delta<0).sum()),100*t['violations']/max(t['loose'],1)]
 out.append([round(x,3) if isinstance(x,float) else x for x in vals])
 if m=='50%' and b==2:print(out[-1])
with (P/'策略审阅.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('缺失 成本 预算 策略 召回% 首位确认% 问题覆盖% 来源等权召回% 平均消耗 失败总数 每10成功新增可行项 每10尝试新增首位 对随机差百分点 胜 平 负 宽松误放%'.split());w.writerows(out)
cross=[]
for k,v in snap['crosswalk'].items():
 if v=='明确零充油':continue
 if k.startswith('ENEOS'):link='https://www.eneos-materials.com/english/products/s_rubber/ep/';note='EP 57F／C 表列 0 PHR、ML 58，形态为 friable/crumb。不能确认压缩键对应独立牌号。'
 elif k.startswith('MITSUI'):
    link=MI;note='目录未确认不带 M 的 4045，禁止替换成 4045M。' if k.endswith('4045') else '目录非油展，油栏横线。保留定性信息，前缀别名单独确认。'
 else:
    first=k.endswith('505A');link=links['S1' if first else 'S2'];note='Non-Oil Grade，仅定性。门尼 '+('45 @100 ℃' if first else '82 @125 ℃')
 cross.append(dict(key=k,old=v,source=link,note=note,action='不新增数值零，不自动合并'))
assert len(cross)==8
for code,note,act in [('L','§2.4、图6和表4场强单位不一致','保留原单位，暂停换算'),('Z','§2.1 未明确未填充对照是否完全同工艺','限定文内描述比较'),('M','表2 门尼20，与 '+links['D']+' 第2页18冲突','3722P 在上限19时暂缓')]:
 cross.append(dict(key=code,source=links[code],note=note,action=act))
save('复核台账.json',cross)
q=read('新题逐项')
bad=[dict(id=x['id'],text=x['text'],before=len(x['sets'][1]),target='ASK') for x in q if x['expected']=='ASK' and x['sets'][1]]
assert [x['before'] for x in bad]==[16,2,4]
save('追问回归.json',bad)
h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for s in read('本地核读记录'):assert h(sources[s['doc']])==s['sha256']
rows=list(csv.reader((P/'接头证据增补.csv').open(encoding='utf-8-sig')))[1:]
assert len(set(x[0] for x in rows))==56 and sum(not x[7] for x in rows)==52
files=[*P.glob('*.py'),*P.glob('[QA]?.json'),P/'新题预设.json',P/'protocol.md',P.parent/'taskD/D2快照.json',*E.glob('*.json'),*P.parent.joinpath('taskF').glob('*.py'),*P.parent.joinpath('taskF').glob('*.cjs'),P.parent/'taskF/无答案复测包.json',P/'文献配对.npz',P/'模型核验.json',P/'文献实验.json']
save('验收.json',dict(python=platform.python_version(),numpy=np.__version__,config=len(r),seeds=[23333+i for i in range(4)],sourceFeasible=den.tolist(),sha256={str(f.relative_to(P.parent)):h(f) for f in files}))
print(den)
