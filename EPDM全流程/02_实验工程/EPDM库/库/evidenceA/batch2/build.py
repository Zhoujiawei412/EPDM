from pathlib import Path
import csv,json,sqlite3,hashlib,re,subprocess,collections,os
B=Path(__file__).resolve().parent
A=B.parent
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def export(file,rows):
    with (B/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def sha(data):return hashlib.sha256(data).hexdigest()
log=[]
papers=[]
for path in sorted((B/'cache').glob('*/record.json')):
    r=json.loads(path.read_text())
    b=(path.parent/'body').read_bytes() if r['sha'] else b''
    if b:assert sha(b)==r['sha']
    r['format']='PDF' if b.startswith(b'%PDF') else 'JSON' if b.startswith(b'{') else '网页或其他' if b else '无响应体'
    if 'patents.google.com' in r['url'] and b:
        text=b.decode('utf8','ignore')
        title=re.search('<title>(.*?)</title>',text,re.S)
        matches=re.findall(r'(?:NORDEL|KEP|Vistalon|Keltan|EPDM)[\s-]*\d{3,5}[A-Z]*|3722P|4725P',text,re.I)
        papers.append(dict(网址=r['url'],题名=' '.join(title[1].split()) if title else '',牌号线索='、'.join(sorted(set(matches)))[:160],状态='待核实施例'))
    log.append(r)
export('采集清单',log)
if papers:export('专利初筛',papers)
base=read(A/'观测台账.csv')
h=read(A/'plus/Dow2014补证.csv')
background=read(A/'plus/中间接头背景.csv')
items=[]
labels={r['字段']:(r['指标'],r['单位'],r['维度']) for r in read(A/'指标字典.csv')}
labels.update(oil_status=('充油状态','类别','加工'),onset=('非线性起始场强','kV/mm','电学'))
def add(g,k,v,method='',temperature='',recipe='',hist='',where='',use='限原文组内描述',note=''):
    name,unit,dim=labels[k]
    items.append(dict(方案='',编号='R2-%04d'%(len(items)+1),场景='直流中间接头' if recipe else '商品原胶',牌号键=g,层级='配方试样' if recipe else '原胶',维度=dim,指标=k,名称=name,原值=v,原单位=unit,标准值=v,单位=unit,方法=method,测试温度=temperature,场强='',配方=recipe,处理历史=hist,来源=source,版本=version,定位=where or 'p1 '+g.split('|')[-1],网址=url,日期='2026-12-13',提取=extract,核对='原文核读' if recipe else '表头定向解析',说明=note,用途=use))
def pdf(prefix):
    global source,url,extract
    r,=[r for r in log if r['key'].startswith(prefix)]
    source='PDF-'+r['key'];url=r['url'];extract='pdftotext -layout'
    return subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(B/'cache'/r['key']/'body'),'-']).decode()
s=pdf('47b9d')
version='Keltan 2021-9 镜像'
assert '2021-9' in s and 'ML1+8' in s
for l in s.split('Keltan Eco')[0].splitlines():
    if not re.match(r'^ +\d{4,5}[A-Z]* +',l):continue
    g='ARLANXEO|KELTAN'+l.split()[0]
    def field(i,j):return l[i:j].strip()
    for i,j,ml,t in [(19,26,'1+4','100'),(26,35,'1+4','125'),(43,51,'1+8','150')]:
        v=field(i,j)
        if v and '(' not in v:
            assert v.isdigit()
            add(g,'mooney_value',v,'ML('+ml+')',t+'℃',use='目录待复核')
    for i,j,k,m in [(62,69,'diene_wt','ENB'),(69,76,'diene_wt','DCPD'),(76,88,'ethylene_wt','C2 基准待核'),(88,98,'oil_phr','phr')]:
        v=field(i,j)
        if v:
            float(v)
            add(g,k,v,m,use='目录待复核')
            if k=='diene_wt':add(g,'diene_type',m,use='目录待复核')
s=' '.join(pdf('0ac60').split())
version='ENEOS '+next(r['sha'][:12] for r in log if r['key'].startswith('0ac60'))
assert '125' in s and 'ML(1+4)' in s
parts=re.split(r'\bEP (T?\d+[A-Z]*)\b',s)
for suffix,body in zip(parts[1::2],parts[2::2]):
    if suffix=='57F':continue
    values=re.search(r'([\d.]+) ([\d.]+) ([\d.]+) (\d+) (Bale|Friable|Crumb)',body)
    assert values,(suffix,body)
    g='ENEOSMATERIALS|EP'+suffix
    add(g,'diene_wt',values[1],'ENB %，组成分母待核')
    add(g,'diene_type','ENB')
    add(g,'ethylene_wt',values[2],'组成分母待核')
    add(g,'mooney_value',values[3],'ML(1+4)','125℃')
    add(g,'oil_phr',values[4],'PHR')
for prefix,suffix in [('b1c5c','505A'),('df6f5','5206')]:
    version='Revision 20220701'
    s=' '.join(pdf(prefix).split())
    assert suffix in s and '20220701' in s and 'Non‐Oil Grade' in s
    g='SUMITOMOCHEMICAL|SUMITOMOEPDM'+suffix
    add(g,'oil_status','Non‐Oil Grade','原厂定性非充油，未换算phr')
    m=re.search(r'ML\(1\+4\) (\d+)°C (\d+) MU',s)
    add(g,'mooney_value',m[2],'ASTM D1646 ML(1+4)',m[1]+'℃')
    for k,std,basis in [('ethylene_wt','D3900','C2+C3'),('diene_wt','D6047','ENB C2+C3+ENB')]:
        add(g,k,re.search(r'([\d.]+) wt% ASTM '+std,s)[1],'ASTM '+std+' '+basis)
    add(g,'diene_type','ENB')
source='Z25';url='https://doi.org/10.1049/hve2.12502';version='2025 High Voltage';extract='公开全文与本地PDF对读'
g='DOW|NORDELIP4725P'
for loading,v in zip([0,10,20,30],['0.142','0.165','0.173','0.205']):
    add(g,'lambda',v,'NETZSCH LFA447','30℃',f'均质 ZnOk {loading} wt.%'+('，ZnOk 2g EPDM17.6g DCP0.4g' if loading==10 else ''),'§2 110℃ 15min + 170℃ 30min 15MPa 水冷3min' if loading else '未填充对照，具体制样待核','表1、§2.5、§3.4 图10a正文',note='供应商原文 DuPont Dow Elastomers LLC，按 NORDEL 4725P 归并，非同批')
export('第二批观测',items)

source='BN20';version='Polymers 2020 12 582';url='https://doi.org/10.3390/polym12030582'
for n,values in zip([0,5,7],['387 412 442','438 451 462','436 450 464']):
    for pct,v in zip([10,25,50],values.split()):
        k='tga'+str(pct)
        labels[k]=(f'失重{pct}%温度','℃','热学')
        add('KELTAN|2470',k,v,'TGA/SDTA851 30℃/min','100–700℃',f'BN {n} wt.% DCP交联','乙醇清洁，烘箱过夜','表2，§2')
        items[-1]['场景']='耐电痕复合材料'
source='ZnO';version='IntechOpen 1014156';url='https://doi.org/10.5772/intechopen.1014156';extract='PDF表1原值提取，组成关联待核'
s=next((B/'cache').glob('b341e*/raw.txt')).read_text(encoding='utf8')
labels['aged_elong']=('老化后断裂伸长率','%','长期可靠性')
for line in s.splitlines():
    a=line.split()
    if a and re.fullmatch(r'(75|59|45)/7.5/(5|15)',a[0]):
        g={'75':'2470','59':'5469Q','45':'2450'}[a[0][:2]]
        for k,i in [('strength',1),('aged',2),('elongation',4),('aged_elong',5)]:
            add('KELTAN|'+g,k,a[i],'五次均值','',a[0]+' 乙烯/DIB/ZnO %','135℃ 7天' if k.startswith('aged') else '老化前','§2.1及表1','牌号关联待核','按乙烯含量暂配，未采用有算术差异的变化率')
            items[-1]['场景']='过氧化物老化'
assert sum(o['来源']=='ZnO' for o in items)==24
s=pdf('d0759')
assert '10.21203/rs.3.rs-10931593/v1' in s and '4640' in s
url='https://doi.org/10.21203/rs.3.rs-10931593/v1'
version='Research Square v1 2026-10-12 预印本'
grade='DOW|NORDELIP4640'
missing=[]
for i,(name,code,unit,measure) in enumerate([
('正直流击穿场强','dc_pos','kV/mm','+DC 2.5 kV/s'),
('负直流击穿场强','dc_neg','kV/mm','-DC 2.5 kV/s'),
('交流击穿场强','ac60','kV/mm','AC 60Hz 1 kV/s'),
('拉伸强度','tensile','MPa','10 mm/min 50%RH'),
('断裂伸长率','elong','%','10 mm/min 50%RH')]):
    for t in [(1,3,5,7,8)[i],(2,4,6,9,10)[i]]:
        fitted=t in (2,4,6,9,10)
        section=re.split(r'(?m)^Table '+str(t)+r'\s+',s)[1]
        rows2=[l.split() for l in section.splitlines() if re.match(r'^\s*(0|5|10|20|30)\s+\d',l)][:5]
        assert [x[0] for x in rows2]==['0','5','10','20','30'],(t,rows2)
        for fill,*vals in rows2:
            assert len(vals)==(3 if fitted else 12 if i<3 else 9),(t,vals)
            for j,v in enumerate(vals):
                tag=['形状参数','尺度参数','B10'][j] if fitted else '试样'+str(j+1)
                if v in ('-','–','—'):
                    missing.append(dict(表号=t,填料phr=fill,列=tag,原值=v,处理='缺失不插补'))
                    continue
                assert float(v)>0
                k=code+(['_shape','_scale','_b10'][j] if fitted else '_raw')
                labels[k]=(name+(tag if fitted else '实测'),'1' if fitted and j==0 else unit,'电学' if i<3 else '力学')
                recipe=f'4640 100g 改性微米SiC 25g 改性纳米hBN {fill}g ZnO 6g 硬脂酸13g DCP1.7g 硫0.3g'
                add(grade,k,v,measure+(' 1mm 油浴 球电极' if i<3 else '')+(' Weibull' if fitted else ''),'25℃' if i<3 else '23℃',recipe,'120℃ 1h、80℃ 30min，200℃ 4MPa 压制',f'表{t} hBN {fill} phr '+tag,'预印本拟合仅对照' if fitted else '预印本实测待复核','材料与制备节，限同组科研使用，不推断接头性能')
                items[-1].update(场景='高压绝缘复合试片',方案=tag,核对='预印本表格解析')
export('试片缺失值',missing)

s=pdf('3a274')
assert '17.5' in s and '2.66' in s and 'MV/mm' in s
source='L';url='https://www.mdpi.com/2073-4360/14/21/4625';version='2022';extract='PDF表4核读'
labels.update(eth_raw=('阈值场强（原表单位存疑）','MV/mm','电学'),beta1=('低场区斜率','1','电学'),beta2=('高场区斜率','1','电学'))
for temp,values in zip([30,40,50,70],['17.5 1.01 2.66','16.5 1.11 2.62','13.8 1.12 2.41','9.5 1.05 2.15']):
    assert values in ' '.join(s.split())
    for k,v in zip(['eth_raw','beta1','beta2'],values.split()):
        add('DuPont|4725P',k,v,'J-E 双对数拟合，逐点40min',f'{temp}℃','EPDM-g-GMO，0.5 phr GMO，2 phr DCP','§2','表4、图6','单位待核' if k=='eth_raw' else '限原文组内描述','表头MV/mm与测试范围kV/mm不一致，禁止自动换算')
        items[-1].update(场景='直流终端',层级='交联试片',场强='5–45 kV/mm')
        if k=='eth_raw':items[-1]['标准值']=''

s=pdf('26868')
assert '4725P' in s and all(v in s for v in ('166.84','56.85','35.06','2.25 kV'))
source='L25';url='https://www.mdpi.com/2073-4360/17/18/2523';version='2025 Polymers 17 2523';extract='公开PDF表1–2和正文逐项核读'
labels.update(tm=('熔融峰温度','℃','热学'),tc_peak=('结晶峰温度','℃','热学'),texo=('交联放热峰温度','℃','加工'),delta_h=('交联反应焓变','J/g','加工'),delta_v=('界面击穿电压增量','kV','电学'))
for j,recipe in enumerate(['未改性对照','0.5 phr AOHBP 2 phr DCP']):
    for k,values in [('tm',['38.26','38.57']),('tc_peak',['22.53','22.75']),('texo',['180.13','182.25']),('delta_h',['11.82','17.37'])]:
        first=k in ('tm','tc_peak')
        assert values[j] in s
        add(g,k,values[j],'DSC' if first else 'DSC 氮气 10℃/min','' if first else '30–220℃',recipe,'§2.1及图7制样' if first else '交联反应过程','表1' if first else '表2')
        items[-1]['场景']='直流附件试片'
    for pressure,v in ([('0','166.84'),('0.6','56.85')] if not j else [('0.6','35.06')]):
        add(g,'breakdown',v,f'DC 0.3 kV/s，压力{pressure} MPa，Weibull','',recipe,'§2.1、§2.5','§3.4 图12正文',note='压力相关体击穿，非界面值；温度待核')
        items[-1].update(场景='直流附件试片',层级='交联试片',方案=pressure+' MPa')
add(g,'delta_v','2.25','DC 0.3 kV/s，压力0.3 MPa','','AOHBP/EPDM-XLPE 相对 EPDM-XLPE','§2.1、§2.6','图13正文',note='差值，不作为任一界面的绝对值或场强')
items[-1].update(场景='直流附件界面',层级='界面')

s=' '.join(pdf('2edec').split())
assert '3760P' in s
source='OX23';version='Polymers 2023 15 2329';url='https://doi.org/10.3390/polym15102329';extract='公开表1、2、4及实验段核读'
labels.update(mh=('最大转矩','N·m','加工'),ml_torque=('最小转矩','N·m','加工'),t10=('硫化T10','min','加工'),t90=('硫化T90','min','加工'),water_angle=('热氧老化序列水接触角','°','长期可靠性'))
for j,angles in enumerate(['104.0 105.5 97.0 95.5 93.5 91.5','108.0 108.1 107.5 105.1 102.6 94.8']):
    recipe='EPDM100 N330 100 硫1.5 TMTD1.5 ZnO5 SA1 KN4006 70 phr '+['#1 无防老剂','#2 RD1 4010-NA 2'][j]
    for k,v in zip(['mh','ml_torque','t10','t90'],['20.29 2.09 1.46 12.23','18.55 2.25 0.98 11.32'][j].split()):
        assert v in s
        add('DOW|NORDELIP3760P',k,v,'GB/T 16584–1996 GT-M2000-A 约5g','170℃',recipe,'硫化仪30min','表1–2 §2.3.1')
        items[-1]['场景']='热氧老化研究'
    for hour,v in zip([0,24,72,120,168,336],angles.split()):
        assert v in s
        add('DOW|NORDELIP3760P','water_angle',v,'JC2000D2 蒸馏水 50%RH','15℃',recipe,f'ISO188:2011 空气120±2℃ {hour}h','表1、4 §2.2.2、2.3.4',note='表面润湿性，非绝缘寿命')
        items[-1]['场景']='热氧老化研究'

s=pdf('78089')
assert 'Jilin Chemical' in s and '4045' in s
source='JL22';version='Polymers 2022 14 1205';url='https://www.mdpi.com/2073-4360/14/6/1205';extract='PDF制样段及期刊网页表1–3核读'
labels.update(m100=('100%定伸应力','MPa','力学'),tga5=('失重5%温度','℃','热学'),tmax=('最大失重速率温度','℃','热学'),residue=('残余质量分数','%','热学'))
def jilin(fill,k,v,aged=False):
    thermal=k in ('tga5','tmax','residue')
    method='STA449 F5 氮气 20℃/min' if thermal else 'ASTM D2240' if k=='hardness' else 'ASTM D412 500 mm/min'
    recipe=f'C{fill} EPDM100 SiO2 {40-fill} CNT {fill} ZnO8 MgO4 4010NA 2 TAIC2 DCP4.5 phr'
    add('JILIN CHEMICAL|4045',k,v,method,'室温至600℃' if thermal else '' if k=='hardness' else '室温',recipe,'160℃ 15MPa MDR最佳时间'+(' 热氧老化150℃ 168h' if aged else ' 未老化'),'§2 表1、'+('表3' if thermal else '表2'),note='未擅自合并为J4045，±含义按原文保留')
    items[-1].update(场景='吉林4045复合试片',标准值=v.split(' ± ')[0])
for k,series in [('hardness','66 71 72 74 75'),('m100','1.7 2.5 3.4 4.8 6.5'),('elongation','863 748 568 382 328'),('strength','19.8 19.9 18.3 16.0 16.5')]:
    for fill,v in zip([0,2,4,8,10],series.split()):jilin(fill,k,v)
for fill,aged,series in [(0,False,'430.8±1.2 488.5±0.2 33.6±0.2'),(0,True,'442.7±1.1 486.0±0.3 34.3±0.3'),(10,False,'434.6±0.9 488.3±0.3 34.1±0.2'),(10,True,'447.6±1.0 489.6±0.4 34.5±0.1')]:
    for k,v in zip(['tga5','tmax','residue'],series.split()):jilin(fill,k,v.replace('±',' ± '),aged)

export('第二批观测',items)
rows=base+h+background+items
fields=list(base[0])+['原编号']
audit=[dict(编号=o['编号'],场景=o['场景'],牌号键=o['牌号键'],指标=o['指标'],处理=o['用途'],备注=o.get('说明','')) for o in items if o['用途']!='限原文组内描述']
export('待核与对照',audit)
tmp=B/'build.tmp'
if tmp.exists():raise RuntimeError('上次临时库仍在，请检查')
db=sqlite3.connect(tmp)
db.row_factory=sqlite3.Row
def table(name,data,keys=None):
    columns=keys or list(data[0])
    db.execute('CREATE TABLE '+name+' ('+','.join(k+' TEXT' for k in columns)+')')
    db.executemany('INSERT INTO '+name+' VALUES ('+','.join('?' for _ in columns)+')',[[r.get(k,'') for k in columns] for r in data])
for o in rows:
    if not o.get('样品键'):o['样品键']='|'.join(o.get(k,'') for k in ['牌号键','来源','层级','配方','处理历史','方案'])+('|' + o['指标'] if o['版本'].startswith('Research Square') else '')
    if not o.get('原单位'):o['原单位']=o['单位']
table('observations',rows,fields)
for name,path in [('grades','牌号映射'),('scenarios','场景字典'),('conflicts','冲突清单'),('sources','来源清单')]:table(name,read(A/(path+'.csv')))
table('downloads',log)
table('review_queue',audit)
table('missing_specimens',missing)
table('observed_grades',[dict(牌号键=g,身份前缀=g.split('|')[0],状态='原库映射' if g in {r['归并键'] for r in read(A/'牌号映射.csv')} else '文献或新键待核') for g in sorted({o['牌号键'] for o in rows if o['牌号键']})])
table('references_oa',read(B/'题录.csv'))
table('patents',papers)
db.executescript("""
CREATE UNIQUE INDEX uid ON observations(编号);
CREATE INDEX lookup ON observations(指标,场景,牌号键);
CREATE VIEW documents AS SELECT DISTINCT 来源,版本,网址 FROM observations;
CREATE VIEW metrics AS SELECT DISTINCT 指标,名称,维度,单位 FROM observations;
CREATE VIEW active AS SELECT * FROM observations WHERE 用途='限原文组内描述' AND 牌号键<>'' AND 网址 LIKE 'https://%' AND 定位<>'';
CREATE VIEW differences AS SELECT 牌号键,指标,replace(测试温度,'.0℃','℃') AS 温度,group_concat(编号) AS 编号,group_concat(DISTINCT 标准值) AS 原始差异 FROM observations WHERE 层级='原胶' AND 指标 IN ('ethylene_wt','diene_wt','oil_phr','mooney_value') GROUP BY 牌号键,指标,温度 HAVING count(DISTINCT CAST(标准值 AS REAL))>1;
CREATE VIEW coverage AS SELECT 场景,维度,指标,层级,方法,测试温度,场强,配方,处理历史,来源,count(*) 观测数,count(DISTINCT 牌号键) 独立牌号数 FROM active GROUP BY 场景,维度,指标,层级,方法,测试温度,场强,配方,处理历史,来源;
""")
def query(sql):return [dict(r) for r in db.execute(sql)]
for name,view in [('覆盖矩阵','coverage'),('差异复核','differences'),('可描述观测','active')]:export(name,query('select * from '+view))
print(query('select 场景,count(*) n,count(distinct 牌号键) g from active group by 场景'))
assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
assert db.execute('select count(*) from active').fetchone()[0]==241+100+4+9+8+12+20+32
assert len(query("select * from active where 指标='oil_phr' and 标准值='0'"))==14
assert not query("select * from active where 标准值='' or 层级='附件系统' or 用途 like '预印本%'")
assert query("select count(distinct 牌号键) n from active where 场景='直流中间接头'")[0]['n']==1
assert len(missing)==3 and len(audit)==540
assert len(log)==len(set(r['url'] for r in log))
assert len({(r['样品键'],r['指标'],r['测试温度'],r['方法'],r['定位']) for r in items})==len(items)
db.commit();db.close()
os.replace(tmp,B/'materials.sqlite')
print(len(rows),collections.Counter(r['format'] for r in log))




