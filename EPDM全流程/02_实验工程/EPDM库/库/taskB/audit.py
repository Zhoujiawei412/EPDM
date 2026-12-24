from service import *
from unittest.mock import patch
import csv,time
tests=[]
def check(group,q,expected,actual):
    tests.append([group,q,str(expected),str(actual),expected==actual])
def run(q):
    try:return search(parse(q))
    except ValueError as e:return str(e)
for q,n in [('必须非充油',16),('必须零充油',14),('必须充油',4),('必须非充油，门尼 ML(1+4)125℃≤45，优先耐热老化',8),('矿缆抗张强度不低于9000 kPa',4),('采煤机拉伸≥9MPa，电阻率≥10¹⁶Ω·cm',1),('中间接头 4725P 30℃ 导热率',1),('中间接头 4725P 50℃ 导热率',0),('直流终端必须非充油',0),('矿缆拉伸>13.5MPa',0),('矿缆拉伸≥13.5MPa',1),('矿缆拉伸8至9MPa',3),('3722P 门尼 ML(1+4)125℃≤19',0),('吉林4045拉伸≥19.9MPa，硬度≥75',0),('吉林4045拉伸≥19.9MPa，硬度≥71',1),('采煤机电阻率≥1e14 Ω·m',2),('矿缆拉伸≥999MPa',0)]:
    y=run(q);check('数值联查',q,n,len(y['matches']) if type(y)==dict else y)
for q,word in [('门尼不超过45','补齐'),('门尼 ML(1+4) ≤45','补齐'),('必须非充油，必须充油','冲突'),('拉伸大于9且不超过9','冲突'),('拉伸≥8psi','单位'),('拉伸≥8MU','单位'),('拉伸≥1e999','范围')]:
    check('条件校验',q,True,word in str(run(q)))
for q,ex in [('不要求非充油',[]),('不排除充油',[]),('优先非充油',['偏好']),('必须非充油，优先耐热老化，国产优先',['必须','偏好','偏好']),('门尼 ML(1+4)125℃目标45',['偏好'])]:
    check('约束强度',q,ex,[r['kind'] for r in parse(q)['rules']])
q='矿缆拉伸≥9MPa'
def mock(value):
    with patch('service.llm',return_value=value):return dispatch('/parse',dict(text=q,online=True))
with patch.dict(os.environ,{},clear=True):check('接口模拟','无密钥',q,dispatch('/parse',dict(text=q,online=True))['card']['text'])
for name,r in [('超时',TimeoutError()),('无效JSON',ValueError()),('服务异常',OSError())]:
    with patch('service.llm',side_effect=r):check('接口模拟',name,True,dispatch('/parse',dict(text=q,online=True))['card']==parse(q))
for value in [{'sql':'DROP TABLE observations'},dict(scene='',grade='',questions=[],rules=[dict(fields,metric='x')])]:
    check('接口模拟','拒绝异常结构',True,'本地' in mock(value)['status'])
a=parse(q)
check('接口模拟','模拟合法响应','在线草稿',mock({k:a[k] for k in ['scene','grade','questions','rules']})['status'])
with patch('service.llm',return_value=dict(ids=[999],summary='x')):
    check('接口模拟','拦截不存在的文献编号',True,'不可用' in dispatch('/summary',a)['summary'])
for q,ex in [('门尼不超过45，ML(1+4)125℃',[('mooney_value','<=','必须')]),('门尼 ML(1+4)125℃≥20，≤45',[('mooney_value','>=','必须'),('mooney_value','<=','必须')]),('必须非充油且优先耐热老化',[('oil','非充油','必须'),('aging','查值','偏好')]),('不允许充油',[('oil','非充油','必须')]),('ENB≥4%且乙烯≥50%',[('diene_wt','>=','必须'),('ethylene_wt','>=','必须')])]:
    check('复审补测',q,ex,[(r['metric'],r['op'],r['kind']) for r in parse(q)['rules']])
check('复审补测','老化温度与测试温度分列',('150','70',''),tuple(parse('热老化150℃70h后拉伸强度≥8 MPa')['rules'][0][k] for k in ('ageC','hours','temp')))
pairs=[('散热和温升',0),('30℃导热率',0),('改性后跳跃输运',1),('导电非线性',1),('压紧后耐压',2),('体击穿场强',2),('层间绝缘',3),('双层界面',3),('过氧化物配方',4),('强度保持',4),('表面润湿性',5),('水滴疏水',5),('热重分析',6),('失重比例',6),('矿用电缆',7),('客户要求',7),('井下',8),('潜油泵绝缘',8),('充电桩',9),('介质损耗',9)]
pairs += [('填料多少影响热量往外传得快慢吗',0),('改性后载流子怎么走',1),('压得更紧材料会更容易被击穿吗',2),('两种材料贴在一起能多承受几千伏',3),('烘箱处理之后还能拉多长',4),('表面遇水会摊开吗',5),('升到几度开始掉重量',6),('煤矿用的基础配方',7),('油田用泵的绝缘胶',8),('电动车补能线缆的介质损耗',9)]
modes=['关键词','语义','混合']
rr=[[q,k,*[next((j for j,d in enumerate(rank(q,mode),1) if d['id']==k),0) for mode in modes]] for q,k in pairs]
for name,head,rows in [('验收明细',['类别','输入','预期','实际','通过'],tests),('检索对照',['输入','目标摘要编号',*modes],rr)]:
    with (B/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)
print([t for t in tests if not t[-1]],len(tests))
stats=[]
for j,mode in enumerate(modes,2):
    nums=[r[j] for r in rr]
    stats.append([mode,nums.count(1),sum(bool(i) for i in nums),round(sum(1/i for i in nums if i)/len(nums),3)])
print(stats)
for part in [rr[:20],rr[20:]]:
 print([sum(r[j]==1 for r in part) for j in range(2,5)])
with closing(connect()) as db:
    coverage=list(map(list,db.execute('select 场景,维度,count(distinct 牌号键),count(*) from active group by 场景,维度')))
mine=[[label,len(search(parse(q))['matches'])] for label,q in [('基础配方','采煤机拉伸强度'),('拉伸过线','采煤机拉伸≥9MPa'),('电阻过线','采煤机电阻率≥1e16Ω·cm'),('两项过线','采煤机拉伸≥9MPa，电阻率≥1e16Ω·cm')]]
assert [v for _,v in mine]==[9,4,2,1]
report=dict(mine=mine,groups=[[g,sum(t[-1] for t in tests if t[0]==g),sum(t[0]==g for t in tests)] for g in dict.fromkeys(t[0] for t in tests)],scores=stats,rows=rr,coverage=coverage,tests=tests,docs=docs)
if (B/'report.in').exists():(B/'审阅与图表.html').write_text((B/'report.in').read_text(encoding='utf-8-sig').replace('DATA_HERE',json.dumps(report,ensure_ascii=False)),encoding='utf8')
assert all(t[-1] for t in tests)
