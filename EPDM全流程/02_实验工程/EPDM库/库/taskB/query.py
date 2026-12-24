from engine import *
import collections
# 核读摘要，与原文逐字引文区分
docs=[
('Z25','图10a，§3.4','均质 ZnOk 填充量变化对应 30℃ 导热率差异，研究面向直流中间接头。','散热 热导率 热传导 温升 导热 ZnOk'),
('L','表4，图6','接枝 GMO 后，电流密度与场强呈两段关系，作者讨论了跳跃输运。表头场强单位待核。','电导 电流 输运 跳跃 导电 接枝 非线性'),
('L25','图12，§3.4','外加压力改变 EPDM 体击穿场强，AOHBP 改性的影响与压力有关。','压紧 接触压力 受压 体击穿 耐压'),
('L25','图13，§2.6','双层界面击穿电压差是改性组相对对照组的增量。','界面 层间 双层 电压增量 XLPE'),
('H','表2，p4–5','175℃ 压硫的过氧化物配方列有空气老化前后拉伸等对照。','热老化 强度保持 老化后 耐热 HVA'),
('OX23','表4','防老剂配方对照可用热氧老化后蒸馏水接触角跟踪表面润湿性。','润湿 疏水 水滴 亲水 接触角'),
('BN20','表2','BN 复合材料的热重分析列出不同失重比例所对应的温度。','热稳定 分解温度 失重 热重 TGA'),
('M','表2、表8','采煤机基础配方有拉伸和体积电阻率结果，客户要求来自优化配方表。','矿缆 采煤机 矿用电缆 客户要求'),
('P','表2','潜油泵绝缘配方对比四种基料的抗张强度、伸长率和体积电阻率。','油井 潜油泵 井下'),
('C','表2','充电电缆三种牌号按同一 BIPB 配方比较介质损耗等性能。','损耗 介损 充电桩 充电电缆 tanδ')]
def tokens(s):
    return set(re.findall('(?=([一-龥]{2}))',s.lower()))|set(re.findall('[a-z0-9]+',s.lower()))
def rank(q,mode):
    q=q.lower()
    if mode=='扩展混合':
        for pattern,term in [
            ('thermal conductivity|传热|把热|热量','散热'),('漏电|导电性|current density','电导'),
            ('压得|压住|压强|pressure','接触压力'),('两层|接合面|interfacial','层间'),
            ('烘箱|热空气|老化.*拉伸|heat aging','老化后'),('水珠|摊开|wetting|contact angle','润湿'),
            ('掉重|掉质量|分解|mass loss','热重'),('煤矿|截煤|mining','矿缆'),
            ('油田|深井|submersible','潜油泵'),('补能|充电枪|dielectric loss','介损')]:
            if re.search(pattern,q):q+=' '+term
        mode='混合'
    def concept(t):
        return {i for i,doc in enumerate(docs) if any(w.lower() in t for w in doc[-1].split())}
    def cos(a,b):return len(a&b)/math.sqrt(len(a)*len(b)) if a and b else 0
    out=[]
    with closing(connect()) as db:
        for i,(s,loc,summary,_) in enumerate(docs):
            a=cos(tokens(q),tokens(summary));b=cos(concept(q),{i})
            z={'关键词':a,'语义':b,'混合':.5*a+.5*b}[mode]
            if z:out.append(dict(id=i,source=s,position=loc,summary=summary,score=round(z,5),url=db.execute('select 网址 from active where 来源=? limit 1',(s,)).fetchone()[0]))
    return sorted(out,key=lambda x:-x['score'])[:3]
def normal(x):return re.sub(r'[\s|_-]','',x.upper())
def exact(o,r):
    age=re.search(r'空气\s*(-?[\d.]+)℃\s*([\d.]+)h',o['处理历史'])
    pressure=re.search(r'压力\s*([\d.]+)\s*MPa',o['方法'])
    for k,v in [('ageC',age and age[1]),('hours',age and age[2]),('pressure',pressure and pressure[1])]:
        if r[k] and (not v or float(v)!=float(r[k])):return False
    return True

def lookup(db,c,r,all_values=False):
    k=r['metric'];op=r['op']
    args=[]
    sql='select * from active where '
    if k=='oil':
        sql+= {'零phr':"指标='oil_phr' AND 标准值='0'",'充油':"指标='oil_phr' AND CAST(标准值 AS REAL)>0",'非充油':"((指标='oil_phr' AND 标准值='0') OR (指标='oil_status' AND 标准值='Non‐Oil Grade'))"}[op]
    else:sql+='指标=?';args.append(k)
    if c['grade']:sql+=' AND instr(norm(牌号键),?)';args.append(normal(c['grade']))
    if c['scene']:
        sql+=" AND (场景=? OR (层级='原胶' AND 场景='商品原胶'))";args.append(c['scene'])
    if r['layer']:sql+=' AND 层级=?';args.append(r['layer'])
    if r['ml']:sql+=' AND instr(方法,?)';args.append('ML('+r['ml']+')')
    if r['temp']:sql+=' AND deg(测试温度)=?';args.append(float(r['temp']))
    if r['condition']:sql+=' AND instr(norm(方法||处理历史||配方||场强),?)';args.append(normal(r['condition']))
    if not all_values and op in ops[1:6]:
        sql+=' AND CAST(标准值 AS REAL)'+op+'?';args.append(float(r['value']))
    if not all_values and op=='区间':
        sql+=' AND CAST(标准值 AS REAL) BETWEEN ? AND ?';args.extend([float(r['value']),float(r['upper'])])
    return [dict(o) for o in db.execute(sql+' order by 牌号键,编号',args) if exact(o,r)]
def search(c):
    c=validate(json.loads(json.dumps(c)))
    if re.search('或者|或是|任选|或|二选一|不能不|不要非|不是不|并非|不允许非|不需要不',c['text']) and c['rules']:
        raise ValueError('存在或选或多重否定，请拆成单一明确需求后重新解析')
    unresolved=[s for s in parse(c['text'])['questions'] if s.startswith('未识别的要求') and not any(r['quote'] and r['quote'] in s for r in c['rules'])]
    groups=[];notes=list(c['questions']);conflicts=[]
    with closing(connect()) as db:
        db.create_function('norm',1,normal)
        db.create_function('deg',1,lambda s:float(s[:-1]) if re.fullmatch(r'-?\d+(?:\.\d+)?℃',s) else None)
        from bridge import matrix
        handoff,conflicts=matrix(db,c,lookup,normal)
        for r in c['rules']:
            rows=lookup(db,c,r)
            if not rows:notes.append(metrics[r['metric']][0]+'未找到对应证据，不能判为满足')
            groups.append(rows)
    hard=[a for a,r in zip(groups,c['rules']) if r['kind']=='必须']
    candidates=set.intersection(*[{o['牌号键'] for o in a} for a in hard]) if hard else set()
    result=[]
    for g in sorted(candidates):
        if any(t['state']!='满足' and c['rules'][t['rule']]['kind']=='必须' for t in handoff['matrix'][g]):continue
        # 原胶与试片允许按商品键关联；同层必须有共同样品
        grouped=collections.defaultdict(list)
        for a,r in zip(groups,c['rules']):
            if r['kind']=='必须':
                filtered=[o for o in a if o['牌号键']==g]
                grouped['原胶' if filtered[0]['层级']=='原胶' else '试片'].append(filtered)
        selected=[]
        for arrays in grouped.values():
            common=set.intersection(*[{o['样品键'] for o in a} for a in arrays])
            if not common:break
            selected.extend(o for a in arrays for o in a if o['样品键'] in common)
        else:
            if c['scene'] and not any(o['场景']==c['scene'] for o in selected):
                notes.append('仅有原胶证据，不计入指定应用场景。清除场景可单查原胶');continue
            result.append(dict(grade=g,ids=sorted(set(o['编号'] for o in selected)),preferences=[[o['编号'] for o in a if o['牌号键']==g and o['样品键'] in {v['样品键'] for v in selected}] for a,r in zip(groups,c['rules']) if r['kind']=='偏好']))
    if any(r['metric'].startswith('aged') and not (r['ageC'] and r['hours']) for r in c['rules']):notes.append('未限定热老化工况，按配方逐条核对')
    if any(r['metric']=='mooney_value' for r in c['rules']):notes=[t for t in notes if '请补齐门尼' not in t]
    if hard and not result:notes.append('没有共同样品满足所列数值条件。可逐项核对，未自动放宽')
    if not hard:notes.append('未指定硬条件，仅展示分项资料')
    if conflicts:notes.append('涉及暂缓证据，详见差异表。未核差异不直接判作冲突')
    if unresolved:
        notes.extend(unresolved)
        notes.append('存在未映射的要求，暂缓联合判断。请将这些要求写成带指标的完整句子后再查询。')
        result=[]
    handoff['unresolved']=unresolved
    handoff['joint']=[m['grade'] for m in result]
    if handoff['reviews']:notes.append('存在来源差异，请检查下方复核清单')
    unknown=bool(re.search('价格|单价|报价|成本|供货|采购|交期|碳足迹|保质期|寿命|使用年限|臭氧|阻燃',c['text']))
    if unknown:notes.append('未知，所问内容超出摘要证据范围。以下片段只供定位。')
    return dict(unknown=unknown,handoff=handoff,card=c,matches=result,groups=groups,conflicts=conflicts,notes=list(dict.fromkeys(notes)),docs=rank(c['text'],c['mode']))
def replay(file):
    old=json.loads(Path(file).read_text(encoding='utf8'))
    if search(old['card'])!=old:raise ValueError('查询结果变化')
    print('复算一致',file)
if __name__=='__main__':
    import sys
    replay(sys.argv[1])
