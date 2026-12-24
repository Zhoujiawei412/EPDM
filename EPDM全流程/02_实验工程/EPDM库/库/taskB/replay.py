"""Read-only replay of the offline demand card with bound parameters."""
from pathlib import Path
import json,sys,sqlite3,re,math
DB=Path(__file__).resolve().parents[1]/'evidenceA/batch2/materials.sqlite'
def norm(s):return re.sub(r'[\s|_-]','',s.upper())
def replay(card):
    if card.get('版本')!='A2-20261213':raise ValueError('快照不匹配')
    c=card['条件']
    if not all(isinstance(v,str) and len(v)<500 for v in c.values()):raise ValueError('输入字段无效')
    db=sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)
    db.create_function('norm',1,norm)
    sql="""SELECT 编号,用途 FROM observations WHERE (用途='限原文组内描述' OR 编号 IN ('A2637','A2690'))"""
    params=[]
    for field,value in [('维度',card.get('维度','')),('场景',c['scene']),('指标',c['metric'])]:
        if value:sql+=' AND '+field+'=?';params.append(value)
    if c['grade']:sql+=' AND instr(norm(牌号键),?)';params.append(norm(c['grade']))
    if c['word']:sql+=" AND instr(norm(名称||方法||配方||处理历史||层级||定位),?)";params.append(norm(c['word']))
    if c['metric']=='mooney_value' and (c['ml'] not in ('1+4','1+8') or not c['temp']):raise ValueError('门尼条件不完整')
    if c['ml']:sql+=' AND instr(方法,?)';params.append('ML('+c['ml']+')')
    if c['temp']:
        db.create_function('temp',1,lambda s:float(s[:-1]) if re.fullmatch(r'-?\d+(?:\.\d+)?℃',s) else None)
        sql+=' AND temp(测试温度)=?';params.append(float(c['temp']))
    if c['lo'] and c['hi'] and float(c['lo'])>float(c['hi']):raise ValueError('边界冲突')
    for field,op in [('lo','>='),('hi','<=')]:
        if c[field]:
            if not c['metric'] or not math.isfinite(float(c[field])):raise ValueError('无效限制')
            sql+=" AND (用途='暂缓' OR CAST(标准值 AS REAL)"+op+"?)";params.append(float(c[field]))
    oil=c['oil']
    if oil in ('必须非充油','明确充油'):
        cond="(指标='oil_status' OR (指标='oil_phr' AND CAST(标准值 AS REAL)=0))" if oil=='必须非充油' else "(指标='oil_phr' AND CAST(标准值 AS REAL)>0)"
        sql+=' AND 牌号键 IN (SELECT 牌号键 FROM active WHERE '+cond+')'
        if not c['metric'] and not c['scene']:sql+=' AND '+cond
    rows=db.execute(sql+' ORDER BY 牌号键,指标,编号',params).fetchall()
    db.close()
    return {'观测':[k for k,s in rows if s!='暂缓'],'暂缓':[k for k,s in rows if s=='暂缓']}
if __name__=='__main__':
    for file in sys.argv[1:]:
        card=json.loads(Path(file).read_text(encoding='utf8'))
        found=replay(card)
        if any(found[k]!=card[k] for k in found):raise RuntimeError('结果变化 '+file)
        print('PASS',file,len(found['观测']),len(found['暂缓']))
