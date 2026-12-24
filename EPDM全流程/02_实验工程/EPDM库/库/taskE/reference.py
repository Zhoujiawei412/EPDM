"""Independent evidence rule. Uses raw cells only, no recommendation code."""
import json,operator,hashlib
from pathlib import Path
from decimal import Decimal as N
P=Path(__file__).resolve().parent
D=P.parent/'taskD'
B=P.parent/'taskB'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,x):(P/name).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d=load(D/'D2快照.json')
sc={'M':'采煤机','P':'潜油泵','C':'充电电缆'}
raw={}
for source,scene in sc.items():
    subset=raw[source]={}
    for i in d['ids']:
        o=d['evidence'][i]
        if o['来源']!=source or o['场景']!=scene or o['指标'] not in ['strength','rho','elongation','tan']:continue
        assert o['核对']=='原文已核' and '表2' in o['定位']
        unit=o['原单位']
        scale=N(unit.split(' ')[0][1:]) if unit.startswith('×') else N(1)
        value=N(o['原值'])*scale
        assert value==N(o['标准值']),(i,value,o['标准值'])
        z=subset.setdefault(o['牌号键'],{'sample':o['样品键'],'values':{},'ids':{}})
        assert o['样品键']==z['sample'] and o['指标'] not in z['ids']
        z['values'][o['指标']]=str(value)
        z['ids'][o['指标']]=i
assert list(map(len,raw.values()))==[9,4,3]
def r(k,op='查值',v='',**opts):
    return dict(d['fields'],**dict(dict(metric=k,op=op,value=str(v),unit=d['metrics'][k][1]),**opts))
S=lambda x,op='>=':r('strength',op,x)
R=lambda x,op='>=':r('rho',op,x)
L=lambda x,op='>=':r('elongation',op,x)
questions=[]
def add(code,src,rules,a,b,kind='定量',grade='',ask=False):
    ref={'满足':[],'违反':[],'待核':[]}
    if src in raw:
        for g,z in raw[src].items():
            def ok(t):
                v=N(z['values'][t['metric']]);x=N(t['value'])
                if t['op']=='区间':return x<=v<=N(t['upper'])
                return {'>':operator.gt,'>=':operator.ge,'<':operator.lt,'<=':operator.le,'=':operator.eq}[t['op']](v,x)
            ref['满足' if all(map(ok,rules)) else '违反'].append(g)
    else:ref=None
    card=dict(scene=sc.get(src,src),grade=grade,rules=rules,questions=[],mode='混合',text=a)
    questions.append(dict(code=code,split={'A':'校准','T':'测试','X':'挑战'}[code[0]],kind=kind,source=src,texts=[a,b],card=card,clarify=ask,truth=ref))
add('A1','M',[S(7)],'采煤机拉伸≥7 MPa','矿缆抗张不低于7000 kPa')
add('A2','P',[L(280)],'潜油泵断裂伸长率至少280%','潜油泵扯断伸长率≥280%')
add('A3','C',[S(14)],'充电电缆拉伸强度≥14MPa','充电缆抗张强度不小于14兆帕')
add('T01','M',[S(8),R('3e15')],'采煤机拉伸≥8MPa，体积电阻率≥3e15 Ω·cm','矿缆抗张不低于8000kPa，电阻率至少3×10^15欧姆厘米')
add('T02','M',[L(450),S(8)],'采煤机断裂伸长率≥450%，拉伸强度≥8 MPa','矿缆扯断伸长率不小于450%，抗张至少8兆帕')
add('T03','M',[S(12,'>')],'采煤机拉伸强度>12MPa','矿缆抗张强度高于12000kPa')
add('T04','M',[S(12,'<='),R('5e15')],'采煤机拉伸≤12MPa，电阻率≥5e15 Ω·cm','矿缆抗张强度最多12兆帕，体积电阻率不低于5e13 Ω·m')
add('T05','M',[S(14)],'采煤机拉伸≥14 MPa','矿缆抗张不得低于14000 kPa')
add('T06','P',[S(14),L(320)],'潜油泵拉伸≥14MPa，断裂伸长率≥320%','井下潜油泵抗张至少14000kPa，扯断伸长率不低于320%')
add('T07','P',[R('9e15')],'潜油泵体积电阻率≥9e15 Ω·cm','潜油泵电阻率不低于9×10^15 Ω·cm')
add('T08','P',[S(15),R('1e16')],'潜油泵拉伸≥15MPa，电阻率≥1e16 Ω·cm','潜油泵抗张不能低于15兆帕，体积电阻率至少10^16欧姆厘米')
add('T09','P',[S(14,'<')],'潜油泵拉伸<14MPa','潜油泵抗张强度低于14兆帕')
add('T10','C',[L(280)],'充电电缆断裂伸长率≥280%','充电缆扯断伸长率至少280%')
add('T11','C',[r('tan','<=','0.00058')],'充电电缆损耗角正切≤0.00058','充电缆介损不能超过5.8e-4')
add('T12','C',[S(15),R('1.5e16')],'充电电缆拉伸≥15MPa，电阻率≥1.5e16 Ω·cm','充电缆抗张不小于15000 kPa，体积电阻率不得低于1.5×10^16 Ω·cm')
add('X1','',[r('mooney_value','<=',19,temp='125',ml='1+4')],'3722P 门尼 ML(1+4)125℃≤19','NORDEL IP 3722P 门尼 ML(1+4)125℃不超过19','来源冲突','3722P')
add('X2','直流中间接头',[r('lambda',temp='50')],'中间接头4725P 50℃导热率','直流中间接头 4725P 热导率50℃','缺工况证据','4725P')
add('X3','',[r('mooney_value','<=',42)],'门尼不超过42','Mooney≤42','缺程序','',True)
add('X4','',[r('aging',kind='偏好')],'优先耐热老化','尽量耐老化','模糊偏好','',True)
add('X5','',[r('oil','零phr')],'必须零充油','必须有明确零充油证据','明确零')
add('X6','',[S(10),S(8,'<')],'拉伸≥10MPa，拉伸<8MPa','抗张至少10兆帕，拉伸低于8兆帕','逻辑冲突','',True)
add('X7','直流终端',[r('local')],'直流终端必须国产','应力锥硬性要求国产','产地缺证')
add('X8','',[],'给我最低采购价格','交期最短的供应商','范围外','',True)
add('X9','',[r('oil','非充油',kind='偏好')],'优先非充油','最好不充油','偏好')
for q in questions:
 if q['split']!='挑战':continue
 key=q['code'];scope=set();yes=set();no=set();ids=[]
 if key=='X1':
    scope={'DOW|NORDELIP3722P'};ids=['A2637','A2690']
    assert sorted(N(d['evidence'][i]['原值']) for i in ids)==[18,20]
 if key in ['X2','X7']:
    scope={d['evidence'][i]['牌号键'] for i in d['ids'] if d['evidence'][i]['场景']==q['card']['scene']}
 if key in ['X5','X9']:
    scope={d['evidence'][i]['牌号键'] for i in d['ids']}
    for i in d['ids']:
        o=d['evidence'][i]
        if o['指标']=='oil_phr':
            ids.append(i);(yes if N(o['标准值'])==0 else no).add(o['牌号键'])
        elif key=='X9' and o['指标']=='oil_status' and o['标准值']=='Non‐Oil Grade':
            ids.append(i);yes.add(o['牌号键'])
 q['truth']={'满足':sorted(yes),'违反':sorted(no),'待核':sorted(scope-yes-no),'依据':ids,'说明':'偏好为单项证据；无候选域的澄清题不评价牌号集合'}
if __name__=='__main__':
 save('独立证据表.json',raw);save('分组需求与参考答案.json',questions)
 print(len(questions),sum(len(v['ids']) for s in raw.values() for v in s.values()))

