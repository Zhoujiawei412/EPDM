from pathlib import Path
from collections import defaultdict
import json,csv,re,hashlib
from decimal import Decimal
B=Path(__file__).resolve().parent
snap=(B/'snapshot.json').read_bytes()
assert hashlib.sha256(snap).hexdigest()=='5a4a516a873986d02fe78adee02614bf775495f0e1f82aaec64cb9515fe3b0d9'
d=json.loads(snap)
def save(name,header,rows):
    with (B/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)

metrics={}
def register(dim,conditions,items):
    for item in items.split():
        k,label,u=item.split('/')
        metrics[k]=(dim,label,u.replace('每','/'),conditions)
register('电学','同配方、温度、场强、厚度、电极及施压时间，交流另核频率','rho/体积电阻率/Ω·cm eps/相对介电常数/1 tan/损耗角正切/1 sigma/直流电导率/S每m breakdown/击穿场强/kV每mm')
register('电学','同界面材料、压力、温度、表面处理及电压历程','interface/界面击穿场强/kV每mm')
register('电学','同几何、边界及材料模型，仅仿真对照','peak/全域峰值场强/kV每mm cone/应力锥根部场强/kV每mm')
register('电学','同长度基准、温度、电压及成缆结构，禁止折算材料电阻率','ir/成缆绝缘电阻/MΩ')
register('热学','同温度、方向和方法，不得由DSC推算','lambda/导热率/W每(m·K)')
register('热学','同DSC程序、热历史与基准，仅表征结构','crystal/结晶度/% tc/结晶温度/℃ heat/升温热流峰/℃ cool/降温热流峰/℃')
register('力学','同配方、硫化制度、试样、温度和加载程序','strength/拉伸强度/MPa elongation/断裂伸长率/% tear/撕裂强度/N每mm hardness/硬度/ShoreA')
register('长期可靠性','同介质、时间、温度、载荷与老化后测试方法','aged/老化后拉伸强度/MPa swell/耐油体积变化率/% life/电老化寿命/h')
register('加工','同转子程序、温度及样品层级','mooney_value/门尼黏度/MU mooney_ml/门尼程序/min mooney_temp/门尼温度/℃')
register('加工','原胶结构协变量，核组成分母、方法和版本，空白不作零','ethylene_wt/乙烯/% propylene_wt/丙烯/% diene_wt/第三单体/% diene_type/第三单体类型/类别 density/密度/g每cm³ oil_phr/充油量/phr mwd/分布描述/类别 form/形态/类别')
register('元数据','不评分','application/用途/文本 note/备注/文本 row_text/整行/文本')
save('指标字典','字段 维度 指标 单位 可比前提',[(k,*v) for k,v in metrics.items()])
mine,pump,ev,term,joint,dow,raw='采煤机 潜油泵 充电电缆 直流终端 直流中间接头 Dow参考配方 商品原胶'.split()
rules={
mine:('strength rho tear elongation','表8要求用于表2仅为回顾性假设，不能推断成缆合格'),
pump:('strength rho elongation swell','耐油及井下热寿命需独立验证'),
ev:('strength elongation rho eps tan','低温曲挠和并用胶结果不可外推'),
term:('sigma breakdown lambda aged cone peak','场强匹配依赖几何与温度，单基体改性不支持跨牌号排序'),
joint:('interface sigma lambda life','接触压力、润滑和热循环需确认，终端数据不移用'),
dow:('strength hardness elongation aged','仅同版配方典型值，不外推到电缆'),
raw:('mooney_value oil_phr ethylene_wt diene_wt','加工窗口与充油要求由用户确认')}
save('场景字典','场景 硬门槛 依据 同条件排序参考 待确认或限制',[(s,'strength >= 9 MPa 且 rho >= 1e16 Ω·cm' if s==mine else '无预设','M 表8 客户要求' if s==mine else '未核定',*v) for s,v in rules.items()])
src={str(x['id']):(x['name'],x['url'],x['doc_date'] or '版次未知',x['fetched_at'],x['content_hash']) for x in d['source']}
for k,title,url,year in [
('M','张洪强等','https://doi.org/10.16105/j.dxdl.1672-6901.202306004','2023'),
('P','陈乾坤等','https://doi.org/10.16105/j.dxdl.1672-6901.202306005','2023'),
('C','高文起等','https://jwc.cwc.net.cn/cn/article/pdf/preview/10.16105/j.dxdl.1672-6901.202202005.pdf','2022'),
('L','Li等 GMO','https://www.mdpi.com/2073-4360/14/21/4625','2022'),
('T','Li等 辅助交联','https://doi.org/10.3390/polym11122083','2019'),
('D','Dow 当前指南',src['20'][1],'表2 PDM-75 版')]:
    src[k]=(title,url,year,'2026-12-12 核查','')
def canon(g):
    return g.replace('MITSUICHEMICALS|MITSUIEPT','MITSUICHEMICALS|')
obs=[]
def add(s,g,k,v,scene,layer,loc,recipe='',history='',method='',temp='',field='',status='原文已核',factor=1,ref='',note='',url='',date='',extract='PDF表格转录复核',variant='',norm=None):
    dim,label,u,_=metrics[k]
    if norm is None:
        norm=str(Decimal(str(v))*factor) if factor!=1 else str(v)
    g=canon(g)
    sample='|'.join([g,s,layer,variant,recipe,history])
    obs.append(dict(编号=ref or f'A{len(obs)+1}',场景=scene,牌号键=g,样品键=sample,层级=layer,方案=variant,维度=dim,指标=k,名称=label,原值=v,原单位=(f'×{factor} ' if factor!=1 else '')+u,标准值=norm,单位=u,方法=method,测试温度=temp,场强=field,配方=recipe,处理历史=history,来源=s,版本=src[s][2],定位=loc,网址=url or src[s][1],日期=date or src[s][3],提取=extract,核对=status,说明=note))
look={(x['grade_key'],x['source_id'],x['field']):x['value_text'] for x in d['observation']}
for x in d['observation']:
    g,i,k,v=x['grade_key'],x['source_id'],x['field'],x['value_text']
    compound=k.startswith('配方试片')
    k=next((b for a,b in [('结晶度','crystal'),('结晶温度','tc'),('空气','aged'),('室温拉伸','strength'),('室温断裂','elongation'),('室温硬度','hardness')] if a in k),k)
    ml=look.get((g,i,'mooney_ml'),'')
    temp=look.get((g,i,'mooney_temp'),'')
    url=re.search(r'https?://[^\s|]+',x['snippet'] or '') if i==1 else None
    sid=str(i)
    if i==1:
        parts=(x['snippet'] or '').split(' | ')
        desc=parts[1] if len(parts)>1 else parts[0]
        link=url[0] if url else src['1'][1]
        sid='表-'+hashlib.sha256((desc+link).encode()).hexdigest()[:10]
        src[sid]=('汇总表转引',link,desc,x['fetched_at'],'')
    add(sid,g,k,v,dow if compound else raw,'配方试样' if compound else '原胶',(x['page_ref'] or g)+(' '+parts[0] if i==1 else ''),
        x['page_ref'] if compound else '',('175℃ tc95+3min'+(' 空气150℃ 70h' if k=='aged' else '')) if compound else '',
        'ML('+ml+')' if k=='mooney_value' and ml else x['field'] if k in ('crystal','tc') else '',
        temp+'℃' if k=='mooney_value' and temp else '室温' if '室温' in x['field'] else '',
        status='版本待核' if compound else '转录待核' if i==1 else '原文待核',ref='DB'+str(x['id']),note=x['snippet'],url=url[0] if url else '',date=x['fetched_at'],extract='本地表导入' if i==1 else '库内摘录/采集',norm=str(x['value_num']) if x['value_num'] is not None else v)

keys={x['grade_key'].split('|')[1].replace('NORDELIP','').replace('NORDEL',''):x['grade_key'] for x in d['grade'] if x['grade_key'].startswith('DOW|')}
aliases={'DOW3722P':keys['3722P'],'KEP510':'KEP|510','KEP210':'KUMHOPOLYCHEM|KEP210','DUTRAL4044':'DUTRAL|TER4044'}
for s,scene,file,power in [('M',mine,'mine',14),('P',pump,'pump',15)]:
    for r in d[file]:
        g=aliases.get(r['alias'],'文献待定|'+r['grade'])
        if s=='M':
            for k,col in [('mooney_value','mooney'),('diene_wt','enb')]:
                add(s,g,k,r[col],scene,'原胶','表2 '+r['grade'],method='ML(1+4)' if col=='mooney' else 'ENB质量分数',temp='125℃' if col=='mooney' else '',note='依表头归为牌号属性，批次未核')
        for k in ['strength','elongation','rho']+(['tear'] if s=='M' else []):
            method={'strength':'GB/T 528-2009','elongation':'GB/T 528-2009','rho':'文中列GB/T 3048.5-2008，试片适用性待核'}.get(k,'') if s=='M' else ('GB/T 2951.11-2008' if k!='rho' else '')
            add(s,g,k,r['resistivity_1e'+str(power) if k=='rho' else k],scene,'配方试样','表2 '+r['grade'],
                '§1.3 EPDM100 ZnO3 改性陶土70 石蜡油5 石蜡1 DCP3 RD1.5 MB1 A172 3' if s=='M' else 'EPDM100 RD1 R983 100 DCP2.7',
                '165℃ 15min' if s=='M' else '175℃ 10min，18–28℃停放16h',method,factor=10**power if k=='rho' else 1)
for g,vals in zip(['DUTRAL|TER4044','双力|J4045',keys['4725P']],['14.8 286 2.3 0.00062 9e15','15.2 323 2.33 0.00058 1.5e16','16.3 260 2.12 0.000459 2.2e16']):
    for k,v in zip('strength elongation eps tan rho'.split(),vals.split()):
        add('C',g,k,v,ev,'配方试样','表2 §2.3、3','EPDM100 BIPB2.8','170℃ 8min，室温停放16h','GB/T 2951.11-2008' if k in ('strength','elongation') else '')
for code,line in zip('3640 3720P 3722P 3745P 4520 4570 4640 4725P'.split(),[
'40 55 1.8 6.6 381 60 6.04','20 70 0.6 7.6 296 75 7.60','18 71 0.5 6.3 257 75 6.57','45 70 0.5 8.6 292 73 8.33',
'20 50 4.9 5.8 305 60 5.57','70 50 4.9 8.4 290 59 7.96','40 55 4.9 7.2 290 59 7.03','25 70 4.9 8.5 234 75 8.10']):
    for j,(k,v) in enumerate(zip('mooney_value ethylene_wt diene_wt strength elongation hardness aged'.split(),line.split())):
        if j<3:
            add('D',keys[code],k,v,raw,'原胶','p2 表1 '+code,method=['ASTM D1646 ML(1+4)','ASTM D3900','ASTM D6047 ENB'][j],temp='125℃' if not j else '')
        else:
            add('D',keys[code],k,v,dow,'配方试样','p4 表2 '+code,'原胶100 N650 115 石蜡油70 DCP40% 8 TMQ1 PDM75 1.3','180℃ tc95+3min'+(' 空气150℃ 70h' if k=='aged' else ''),'ASTM 编号未列','室温' if k!='aged' else '')
for r in d['results/terminal']:
    for k,v in [('sigma',r['conductivity']),('cone',r['published'])]:
        fig=k=='sigma'
        add('T','DuPont|4725P',k,v,term,'交联试片' if fig else '附件系统','图3b' if fig else '图5及正文',r['material'],'见§2','图读' if fig else '有限元','50℃' if fig else '','10 kV/mm' if fig else '',status='图读待核' if fig else '原文仿真近似',extract='旧研究图读' if fig else '正文复核',variant=r['material'])
for variant,vals in [('EPDM',['39.36','23.73','45.4']),('EPDM-g-GMO',['39.51','22.73','14.5'])]:
    for k,v in zip(['heat','cool','peak'],vals):
        sim=k=='peak'
        add('L','DuPont|4725P',k,v,term,'附件系统' if sim else '交联试片','图10正文' if sim else '表3',variant+' 见§2','见§2 制样','电热耦合有限元' if sim else 'DSC',status='原文仿真近似' if sim else '原文已核',variant=variant)
groups=defaultdict(list)
cross=defaultdict(list)
for o in obs:
    if o['来源'].startswith('表-') and o['网址'].startswith('file:'):
        o['说明']='未提取公开网址。'+o['说明']
    groups[o['样品键'],o['指标'],o['方法'],o['测试温度'],o['场强'],o['标准值']].append(o)
    if o['层级']=='原胶' and o['指标'] not in ('application','row_text','note','form','mwd'):
        cross[o['牌号键'],o['指标']].append(o)
conf=[]
def numeric(v):
    try:return Decimal(v)
    except ArithmeticError:return v
for (g,k),rows in cross.items():
    if len({numeric(o['标准值']) for o in rows})>1:
        for o in rows:
            conf.append((g,k,o['编号'],o['来源'],o['原值'],o['方法'],o['测试温度'],'跨来源差异，先核版本、口径与程序，暂缓'))
for o in obs:
    if o['场景']==dow and o['牌号键']!=keys['4725P']:
        conf.append((o['牌号键'],o['指标'],o['编号'],o['来源'],o['原值'],o['处理历史'],o['测试温度'],'同网址配方不同，分组保留'))
save('冲突清单','牌号键 指标 编号 来源 原值 程序或历史 温度 处理',sorted(conf))
blocked={x[2] for x in conf if x[-1].startswith('跨')}
unique=[]
for rows in groups.values():
    o=rows[0].copy()
    o['关联编号']=' '.join(r['编号'] for r in rows)
    o['用途']='暂缓' if o['编号'] in blocked or '待核' in o['核对'] else '仿真对照' if '仿真' in o['核对'] else '限原文组内描述'
    unique.append(o)
save('观测台账',' '.join(unique[0]),[r.values() for r in unique])
save('来源清单','来源 名称 路径或网址 版次 登记或核查时间 库内哈希 原始条数',[(k,*v,sum(o['来源']==k for o in obs)) for k,v in src.items()])
save('牌号映射','原键 归并键 供应商 牌号 类型 库内冲突',[(x['grade_key'],canon(x['grade_key']),x['supplier'],x['grade'],x['material_class'],x['conflict']) for x in d['grade']])
matrix=defaultdict(list)
for o in unique:
    if o['维度']!='元数据':
        matrix[tuple(o[k] for k in '场景 维度 指标 层级 来源 方法 测试温度 场强 配方 处理历史 核对 用途'.split())].append(o)
for scene,(cols,_) in rules.items():
    for k in set(cols.split())|{'lambda','life','strength','rho','mooney_value'}:
        if not any(key[0]==scene and key[2]==k for key in matrix):
            matrix[scene,metrics[k][0],k,*(['']*7),'无记录','缺口']=[]
save('覆盖矩阵','场景 维度 指标 层级 来源 方法 温度 场强 配方 历史 核对 用途 观测数 独立牌号数 牌号键', [(*key,len(rows),len(gs),'、'.join(gs)) for key,rows in sorted(matrix.items()) for gs in [sorted({o['牌号键'] for o in rows})]])
gaps=[]
for key,rows in sorted(matrix.items()):
    scene,dim,k,layer,s,m,t,e,recipe,h,state,use=key
    missing=[]
    if not rows:
        missing=['本快照无该场景记录，不从其他层级填补']
    else:
        if use=='暂缓':missing.append('核对原文、版本和冲突')
        if use=='仿真对照':missing.append('无系统实测')
        if not m:missing.append('方法')
        if not t and dim!='加工':missing.append('测试温度')
        if not e and dim=='电学' and layer!='附件系统':missing.append('场强')
        if k in ('eps','tan'):missing.append('频率')
        if s in ('M','P','C','L','T'):missing.append('供应商或批次一致性')
    if missing:gaps.append((scene,k,layer,s,state,'、'.join(missing),' '.join(o['编号'] for o in rows)))
save('数据缺口','场景 指标 层级 来源 状态 缺口或处理 观测编号',gaps)
assert all(o['网址'].startswith('http') and o['定位'] for o in unique if o['用途']!='暂缓')
assert len({o['编号'] for o in obs})==len(obs)
assert sum(len(rows) for rows in groups.values())==2594+54+12+15+56+8+6
assert {o['原值'] for o in unique if o['牌号键']==keys['3722P'] and o['指标']=='mooney_value' and o['用途']=='暂缓'}>={'18','20'}
assert not any(o['来源']=='P' and o['层级']=='原胶' for o in obs)
for source,n in [('M',9),('P',4),('C',3)]:
    assert len({o['牌号键'] for o in unique if o['来源']==source and o['指标']=='rho'})==n
measured={o['牌号键']:Decimal(o['标准值']) for o in obs if o['来源']=='M' and o['指标']=='rho'}
passed=[o['牌号键'] for o in obs if o['来源']=='M' and o['指标']=='strength' and Decimal(o['标准值'])>=9 and measured[o['牌号键']]>=Decimal('1e16')]
assert passed==['文献待定|2032PM']
hold=d['results/grade_holdout']
assert all(not any(int(r['passed']) for r in sorted(hold,key=lambda r:-float(r[k]))[:3]) for k in ('rule','ridge','bayes'))
print(len(obs),len(unique),len(set(canon(x['grade_key']) for x in d['grade'])),len(conf),len(matrix),len(gaps),len(d['results/predictions']),passed)
from collections import Counter
print(Counter(o['用途'] for o in unique))
