"""B→C 单项判据和证据索引。联合判断独立保留。"""
from engine import DB,B,hashlib
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
version={p.name:digest(p) for p in (DB,B/'bridge.py',B/'query.py',B/'engine.py',B/'service.py')}
def matrix(db,c,lookup,normal):
    grades={o[0] for o in db.execute('select distinct 牌号键 from active') if normal(c['grade']) in normal(o[0])}
    reviews=[]
    held={}
    blocked=set()
    for diff in db.execute('select * from differences order by 牌号键,指标,温度'):
        g,k,temp,ids,_=diff
        if normal(c['grade']) not in normal(g):continue
        rows=[dict(db.execute('select * from observations where 编号=?',(i,)).fetchone()) for i in ids.split(',')]
        for j,r in enumerate(c['rules']):
            if k!=r['metric'] or r['layer'] not in ('','原胶'):continue
            if r['temp'] and (not temp or float(r['temp'])!=float(temp.rstrip('℃'))):continue
            subset=[o for o in rows if (not r['ml'] or 'ML('+r['ml']+')' in o['方法']) and normal(r['condition']) in normal(o['方法']+o['处理历史']+o['配方']+o['场强'])]
            if not subset:continue
            grades.add(g)
            pause=[o for o in subset if o['用途']=='暂缓' and o['核对']=='原文已核']
            held.update({o['编号']:o for o in pause})
            confirmed=len({o['标准值'] for o in pause})>1
            if pause:blocked.add((g,j))
            reviews.append(dict(rule=j,grade=g,status='冲突' if confirmed else '暂缓待核' if pause else '待核差异',records=subset))
    table={g:[] for g in sorted(grades)}
    index={}
    for j,r in enumerate(c['rules']):
        yes=lookup(db,c,r)
        observed=lookup(db,c,r,True) if r['metric']!='oil' else lookup(db,c,dict(r,op='充油'))+lookup(db,c,dict(r,op='非充油'))
        index.update({o['编号']:o for o in observed})
        for g in table:
            good=[o['编号'] for o in yes if o['牌号键']==g]
            other=[o['编号'] for o in observed if o['牌号键']==g and o['编号'] not in good and not (r['op']=='零phr' and o['指标']=='oil_status')]
            state='满足' if good else '违反' if other else '证据不足'
            if (g,j) in blocked:
                state='冲突' if any(v['grade']==g and v['rule']==j and v['status']=='冲突' for v in reviews) else '证据不足'
            table[g].append(dict(rule=j,state=state,hit=good,miss=other))
    return dict(schema='EPDM.B-C/1',sha256=version,matrix=table,records=index,reviews=reviews),list(held.values())
