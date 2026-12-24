import re,json,sqlite3,hashlib,unicodedata,math
from pathlib import Path
from contextlib import closing
B=Path(__file__).resolve().parent
DB=B.parent/'evidenceA/batch2/materials.sqlite'
def connect():
    db=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
    db.row_factory=sqlite3.Row
    return db
with closing(connect()) as db:
    metrics={r[0]:[r[1],r[2]] for r in db.execute('select 指标,名称,单位 from active group by 指标')}
    scenes=[r[0] for r in db.execute('select distinct 场景 from active order by 1')]
metrics['oil']=['非充油证据','类别']
metrics['local']=['国产来源','类别']
metrics['aging']=['热老化偏好','']
aliases={'mooney_value':'门尼(?:黏度|粘度)?|mooney|ML(?=[( ])','rho':'体积电阻率|电阻率|ρ','strength':'拉伸强度|抗张(?:强度)?|拉伸|抗拉强度','diene_wt':'ENB(?:含量)?|第三单体含量','ethylene_wt':'乙烯(?:含量)?','lambda':'导热率|热导率','oil_phr':'充油量','oil':'非充油|不充油|零充油|充油','local':'国产','aging':'耐热老化|耐老化','aged':'老化后拉伸强度','delta_v':'界面击穿电压增量','breakdown':'击穿场强','elongation':'断裂伸长率|扯断伸长率','water_angle':'接触角'}
for k,(n,u) in metrics.items():
    if k not in aliases and k not in ('oil_status','diene_type'):aliases[k]=re.escape(n)
pat=re.compile('|'.join('(?P<'+k+'>'+aliases[k]+')' for k in sorted(aliases,key=lambda k:-len(metrics[k][0]))),re.I)
ops=['查值','>=','>','<=','<','=','区间','目标','非充油','零phr','充油']
fields=dict(ageC='',hours='',pressure='',metric='strength',op='查值',value='',upper='',unit='MPa',temp='',ml='',layer='',condition='',kind='必须',quote='')
def condition(k,**kw):
    return dict(fields,**dict(dict(metric=k,unit=metrics[k][1]),**kw))
def norm(s):return unicodedata.normalize('NFKC',s).replace('℃','°C')
num=r'-?\d+(?:\.\d+)?(?:e[+-]?\d+)?'
units=r'W/\(m·K\)|kV/mm|MPa|kPa|Pa|MU|phr|%|Ω[·.]?cm|Ω[·.]?m|N/mm|kV|[a-zA-Z]+(?![a-zA-Z])'
def parse(text):
    if type(text)!=str or len(text)>2000:raise ValueError('需求限制为2000字')
    q=norm(text.replace('10¹⁶','1e16')).replace('兆帕','MPa').replace('千帕','kPa').replace('欧姆厘米','Ω·cm')
    q=q.replace('不能低于','不低于').replace('不能高于','不高于').replace('至少达到','至少').replace('不能超过','不超过').replace('不得低于','不低于').replace('不得超过','不超过')
    q=re.sub(r'[,;、]\s*(?=(?:-?\d+(?:\.\d+)?\s*°C\s*\d+\s*(?:h|小时)|压力\s*\d))',' ',q,flags=re.I)
    q=re.sub(r'[,;、]\s*(?=ML\s*\(|[<>≤≥]|不大于|不小于|不超过|不低于|不高于|上限|下限)',' ',q,flags=re.I)
    q=re.sub(r'(?:并且|且|同时|并)(?=必须|优先|尽量|偏好|非充油|不充油|门尼|乙烯|ENB|体积电阻率|拉伸|抗张)',',',q)
    scene=next((s for s in scenes if s in q),'')
    for word,s in [('中间接头','直流中间接头'),('应力锥|终端','直流终端'),('矿缆|采煤','采煤机'),('充电缆','充电电缆'),('吉林.*4045','吉林4045复合试片')]:
        if not scene and re.search(word,q):scene=s
    grade=re.search(r'(?<![\d.])(?:KEP-?\d{3}|EP\s?T?\d{2,4}[A-Z]*|\d{4}(?:PM|MH|HM|P|M|A|C|Q)|505A|4045)(?![a-z0-9])',q,re.I)
    card=dict(text=text,scene=scene,grade=grade[0] if grade else '',rules=[],questions=[],mode='混合')
    ask=card['questions'].append
    for part in re.split('[,;。\\n、]',q):
        ms=list(pat.finditer(part))
        if not ms and re.search(r'必须|不得|要求|达到|[≥≤><]|至少|不低于|不高于|小时|\d\s*°C',part):
            ask('未识别的要求，请补充或拆分：'+part)
        for i,m in enumerate(ms):
            k=m.lastgroup
            frag=part[:ms[i+1].start() if i+1<len(ms) else None] if not i else part[m.start():ms[i+1].start() if i+1<len(ms) else None]
            if m[0].upper()=='ML' and i and ms[i-1].lastgroup=='mooney_value':continue
            if i+1<len(ms) and ms[i+1][0].upper()=='ML' and k=='mooney_value':frag=part
            r=condition(k,quote=frag,kind='偏好' if re.search('优先|尽量|最好|偏好|目标',frag) else '必须')
            if k=='oil':
                if re.search('不要求|不限制|不限|不排除|无需|都可|均可|不必',frag):continue
                if re.search('不能不|不要非|并非|不是不|不需要不|不必不|不允许非',frag):ask('请确认充油要求的否定范围');continue
                if re.search('零充油|0 *phr',frag,re.I):r['op']='零phr'
                elif re.search('非充油|不充油|排除充油|不要充油|不允许充油|拒绝充油|不含油|禁止充油|不得充油',frag):r['op']='非充油'
                elif re.search('必须充油|只要充油|明确充油|优先充油',frag):r['op']='充油'
                else:ask('请确认是否允许充油');continue
            elif k in ('local','aging'):
                if not re.search('必须|硬性',frag):r['kind']='偏好'
                if k=='aging':ask('耐热老化需指定介质、时长、温度与考核指标')
            else:
                ml=re.search(r'1\s*\+\s*([48])',frag)
                if ml and k=='mooney_value':r['ml']='1+'+ml[1]
                temp=re.search('('+num+r')\s*°?C(?![a-z])',frag,re.I)
                if '老化' in frag and k=='strength':
                    k='aged'
                    r['metric']=k
                if k.startswith('aged'):
                    dur=re.search(r'(\d+)\s*(?:h|小时)',frag,re.I)
                    if temp:r['ageC']=temp[1]
                    if dur:r['hours']=dur[1]
                elif temp:r['temp']=temp[1]
                pressure=re.search(r'压力\s*(\d+(?:\.\d+)?)\s*MPa',frag,re.I)
                if pressure and k in ('breakdown','delta_v'):r['pressure']=pressure[1]
                clean=re.sub(r'ML\s*\(\s*1\s*\+\s*[48]\s*\)','',frag,flags=re.I)
                if temp:clean=clean.replace(temp[0],'')
                clean=re.sub(r'([0-9.]+) *(以上|以下)',lambda a: ('>=' if a[2]=='以上' else '<=')+a[1],clean)
                clean=re.sub(r'(\d+\.?\d*)\s*[×x*]\s*10\^?(\d+)',r'\1e\2',clean)
                clean=re.sub(r'10\^(\d+)',r'1e\1',clean)
                bounds={'上限':'<=','下限':'>=','不超过':'<=','不高于':'<=','至多':'<=','最多':'<=','以下':'<=','不大于':'<=','不低于':'>=','不小于':'>=','至少':'>=','高于':'>','大于':'>','小于':'<','低于':'<','≤':'<=','≥':'>=','等于':'=','目标值':'目标','目标':'目标'}
                ran=re.search('('+num+r')\s*(?:至|到|~|–|-)\s*('+num+r')\s*('+units+')?',clean,re.I)
                matches=list(re.finditer('('+'|'.join(bounds)+r'|>=|<=|[=<>])\s*('+num+r')\s*('+units+')?',clean,re.I))
                if ran:r.update(op='区间',value=ran[1],upper=ran[2],unit=ran[3] or r['unit'])
                elif matches:
                    for x in matches:
                        rr=dict(r,op=bounds.get(x[1],x[1]),value=x[2],unit=x[3] or r['unit'])
                        if rr['op']=='目标':rr['kind']='偏好'
                        card['rules'].append(rr)
                    continue
                elif re.search(r'[<>≤≥]|低于|高于|至少|大于|小于|不超过|上限|下限',clean):
                    ask('未识别比较边界，请修改对应查值项')
                elif re.search(r'\d',clean) and k=='mooney_value':ask('门尼数字缺比较方向，请确认')
            card['rules'].append(r)
    if re.search('不含油|无油胶',q) and not any(x['metric']=='oil' for x in card['rules']):card['rules'].append(condition('oil',op='非充油',quote=q))
    if not card['rules']:ask('未提取到明确条件，请添加指标或查阅资料片段')
    if re.search('或|任选',q):ask('请拆开或选条件后分别查询')
    for r in card['rules']:
        if r['metric']=='mooney_value' and (not r['temp'] or not r['ml']):ask('请补齐门尼程序和测试温度')
    return card
def validate(card):
    if not isinstance(card,dict) or set(card)!=set('text scene grade rules questions mode'.split()):raise ValueError('需求卡字段错误')
    if any(type(card[k])!=str for k in ['text','scene','grade','mode']) or card['scene'] not in ['']+scenes or card['mode'] not in ['混合','关键词','语义','扩展混合']:raise ValueError('场景或模式错误')
    if not isinstance(card['questions'],list) or any(type(v)!=str for v in card['questions']):raise ValueError('追问格式错误')
    if type(card['rules'])!=list or len(card['rules'])>24:raise ValueError('最多24项')
    if len(card['text'])>2000:raise ValueError('需求过长')
    limits={}
    for r in card['rules']:
        if type(r)!=dict or set(r)!=set(fields) or any(type(v)!=str or len(v)>2000 for v in r.values()):raise ValueError('条件结构无效')
        k=r['metric'];op=r['op']
        if op=='查值' and re.search(r'[<>≤≥]|低于|高于|至少|大于|小于|不超过|上限|下限',r['quote']):raise ValueError('检测到未解析的比较条件，请手动填写比较符和数值')
        if k not in metrics or op not in ops or r['kind'] not in ['必须','偏好'] or r['layer'] not in ['','原胶','配方试样','交联试片','界面']:raise ValueError('请选择合法字段')
        if (k=='oil')!=(op in ops[-3:]) or (k in ('local','aging','diene_type','oil_status') and op!='查值'):raise ValueError('指标和比较符不匹配')
        for key in ('ageC','hours','pressure'):
            v=r[key]
            if not v:continue
            if (key=='pressure' and k not in ('breakdown','delta_v')) or (key!='pressure' and not k.startswith('aged')):raise ValueError('工况与指标不匹配')
            if not re.fullmatch(num,v) or not math.isfinite(float(v)) or (key!='ageC' and float(v)<0):raise ValueError('工况数值错误')
            r[key]=str(float(v))
        if k=='mooney_value':
            if r['ml'] not in ('1+4','1+8') or not r['temp']:raise ValueError('请补齐门尼程序和测试温度')
        elif r['ml']:raise ValueError('仅门尼使用ML程序')
        if r['temp'] and (not re.fullmatch(num,r['temp']) or not math.isfinite(float(r['temp']))):raise ValueError('测试温度请用摄氏度数值')
        if op=='目标' and r['kind']!='偏好':raise ValueError('目标仅可用作偏好')
        if (op=='查值' or k=='oil') and r['value']:raise ValueError('请指定数值比较方向')
        if op!='区间' and r['upper']:raise ValueError('第二个值仅限区间')
        u=metrics[k][1]
        factor={u.lower():1}
        if u=='MPa':factor.update(kpa=.001,pa=.000001)
        if k=='rho':factor.update({'ωm':100,'ω·m':100,'ωcm':1})
        key=r['unit'].lower().replace('.','·')
        if key not in factor:raise ValueError('单位不匹配，标准单位 '+u)
        for col in ('value','upper'):
            if not r[col]:continue
            if not re.fullmatch(num,r[col],re.I):raise ValueError('请输入合法数字')
            from decimal import Decimal
            v=float(Decimal(r[col])*Decimal(str(factor[key])))
            if not math.isfinite(v):raise ValueError('数值超出范围')
            r[col]=str(v)
        r['unit']=u
        if op in ops[1:8] and not r['value'] or op=='区间' and not r['upper']:raise ValueError('缺少边界数值')
        if op=='区间' and float(r['value'])>float(r['upper']):raise ValueError('上下限冲突')
        if r['kind']=='偏好':continue
        key=(k,r['ml'],float(r['temp']) if r['temp'] else None,r['condition'],r['layer'],r['ageC'],r['hours'],r['pressure'])
        a,b=limits.get(key,((-math.inf,False),(math.inf,False)))
        if k=='oil':
            if op=='充油':a=(1,False)
            else:b=(0,True)
        if op in ('>=','>','=','区间'):a=max(a,(float(r['value']),op=='>'))
        if op in ('<=','<','=','区间'):b=min(b,(float(r['upper'] or r['value']),op!='<')) if b[0]!=math.inf else (float(r['upper'] or r['value']),op!='<')
        limits[key]=a,b
        if a[0]>b[0] or a[0]==b[0] and (a[1] or not b[1]):raise ValueError('上下限或充油条件冲突')
    return card

