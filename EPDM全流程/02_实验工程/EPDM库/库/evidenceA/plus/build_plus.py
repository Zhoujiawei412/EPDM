from pathlib import Path
import csv,json,hashlib,re,subprocess,sys
B=Path(__file__).resolve().parent
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(name,rows):
    with (B/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
old=read(B.parent/'观测台账.csv')
log=read(B/'采集日志.csv')
url=next(x['URL'] for x in log if x['代号']=='Dow2014')
pdf=next((B/'cache').glob('https*cheminno*'))
digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
if digest!='a2c1fa8f308b467e37d7adce293d9a442569e45f80d4b592d4b386606334f412':
    raise ValueError('版次变化，请先核对原件')
pages=subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(pdf),'-']).decode().split('\f')
assert '265-11001-0414X' in ''.join(pages)
keys={re.sub('^DOW[|]NORDEL(IP)?','',o['牌号键']):o['牌号键'] for o in old if o['牌号键'].startswith('DOW|')}
past={(o['牌号键'],o['指标']):o for o in old if o['来源']=='20' and o['场景']=='Dow参考配方'}
cols=[
('strength','拉伸强度','MPa','Tensile Strength, MPa',0),
('elongation','断裂伸长率','%','Elongation, %',0),
('hardness','硬度','Shore A','Hardness, Shore A',0),
('m100','100%定伸应力','MPa','Modulus at 100% Elongation, MPa',0),
('aged','老化后拉伸强度','MPa','Tensile Strength, MPa',1),
('aged_elong','老化后断裂伸长率','%','Elongation, %',1),
('aged_hard','老化后硬度','Shore A','Hardness, Shore A',1),
('aged_m100','老化后100%定伸应力','MPa','Modulus at 100% Elongation, MPa',1)]
plus=[]
for page,n in [(4,7),(5,6)]:
    lines=[' '.join(l.split()) for l in pages[page-1].splitlines()]
    grades=re.findall(r'IP (\w+)',next(l for l in lines if l.startswith('IP ')))
    assert len(grades)==n and all(x in ' '.join(lines) for x in ['HVA #2','175°C','Aged in Air 70 Hours at 150°C'])
    for k,label,u,prefix,aged in cols:
        series=[l[len(prefix):].split() for l in lines if l.startswith(prefix)]
        assert len(series)==2 and len(series[aged])==n
        for g,v in zip(grades,series[aged]):
            prior=past.get((keys[g],k))
            if prior:assert float(prior['标准值'])==float(v)
            plus.append(dict(编号='H'+str(len(plus)+1),原编号=prior['编号'] if prior else '',场景='Dow参考配方',牌号键=keys[g],层级='配方试样',维度='长期可靠性' if aged else '力学',指标=k,名称=label,原值=v,标准值=v,单位=u,方法='ASTM，编号未列',测试温度='' if aged else '室温',场强='',配方='原胶100 N650 115 石蜡油70 DCP40% 8 TMQ1 HVA#2 1 phr',处理历史='175℃ tc95+3min'+(' 空气150℃ 70h' if aged else ''),来源='H',版本='265-11001-0414X',定位=f'p{page} 表2 IP {g} '+prefix,网址=url,日期='2026-12-13',提取='PDF文本逐列解析，文件哈希锁定',核对='旧值吻合' if prior else '原表解析',用途='限原文组内描述'))
assert len(plus)==104 and len(past)==sum(bool(r['原编号']) for r in plus)==28
write('Dow2014补证.csv',plus)
extra=[]
for code,k,name,v,u,where,condition,link in [
('Z','breakdown','直流特征击穿场强','152.9','kV/mm','§2.5、3.2 图4a正文','未填充EPDM','10.1049/hve2.12366'),
('Z','breakdown','直流特征击穿场强','180.6','kV/mm','§2.5、3.2 图4a正文','10 wt.% h-BN/EPDM','10.1049/hve2.12366'),
('J','lambda','导热率','0.30','W/(m·K)','表2','模型中EPDM','10.3390/en14175401'),
('J','eps','相对介电常数','2.90','1','表2','模型中EPDM','10.3390/en14175401'),
('J','cp','比热容','0.73','J/(g·K)','表2','模型中EPDM','10.3390/en14175401')]:
    exp=code=='Z'
    extra.append(dict(编号=code+str(len(extra)+1),场景='直流中间接头',牌号键='',层级='配方试样' if exp else '附件系统模型输入',维度='电学' if k!='lambda' and k!='cp' else '热学',指标=k,名称=name,原值=v,标准值=v,单位=u,方法='油浴 0.2mm 0.5kV/s Weibull' if exp else '仿真参数',测试温度='',场强='',配方=condition,处理历史='见§2.2，预选组具体热历史待核' if exp else '',来源=code,版本='2024' if exp else '2021',定位=where,网址='https://doi.org/'+link,日期='2026-12-13',提取='公开论文正文核读',核对='未定位商品牌号',用途='仅背景，禁止牌号判断'))
write('中间接头背景.csv',extra)
rows=[o for o in old if o['用途']=='限原文组内描述']+plus
assert len(rows)==241 and len({o['编号'] for o in rows})==241
write('组内描述索引.csv',[{k:o[k] for k in '编号 场景 牌号键 层级 维度 指标 名称 标准值 单位 方法 测试温度 场强 配方 处理历史 来源 定位 网址'.split()} for o in rows])
payload=json.dumps([rows,extra],ensure_ascii=False).replace('</','<\\/')
(B/'任务A证据图谱.html').write_text((B/'view.html.in').read_text(encoding='utf-8-sig').replace('__DATA__',payload),encoding='utf8')
print(len(rows),'rows',len(extra),'background')

