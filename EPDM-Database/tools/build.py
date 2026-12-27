"""由 CSV 快照重建 SQLite 和纯离线网页。Python 3.9+ 无第三方依赖。"""
from pathlib import Path
import csv, sqlite3, json, collections
root=Path(__file__).resolve().parents[1]
numeric=set('原报_phr 原报_wt% 折算_phr 二烯_wt% 乙烯目录_% E/(E+P)_% 门尼_MU 温度_℃ 区间温度_℃ 密度_g/cm³ 丙烯目录_% 原库phr 原报phr 原报质量百分数 估算phr'.replace(' ','|').replace('_',' ').split('|'))
def read(name):
    with (root/'data'/(name+'.csv')).open(encoding='utf-8-sig',newline='') as h:
        return [{k:None if v=='' else float(v) if k in numeric else v for k,v in r.items()} for r in csv.DictReader(h)]
def index(rows,field='记录键'):
    out=collections.defaultdict(list)
    for r in rows:
        out[r[field]].append({k:v for k,v in r.items() if k not in (field,'厂家','牌号')})
    return out
def build():
    tables={k:read(k) for k in 'grades oil_review variants identity observations sources references literature literature_links'.split()}
    g=tables['grades']
    assert len(g)==len(set(i['记录键'] for i in g))
    assert set(index(g))==set(index(tables['oil_review']))
    sources={i['编号']:i for i in tables['sources']}
    assert all(i['来源'] in sources for i in tables['observations'])
    for i in g:
        x,y=i['原报 phr'],i['原报 wt%']
        assert (x==0)==(i['充油状态']=='明确未充油'),i
        assert ((x or 0)>0 or (y or 0)>0)==(i['充油状态']=='已充油·有定量'),i
        if i['折算 phr'] is not None:assert abs(i['折算 phr']-100*y/(100-y))<0.005
    db=root/'epdm.sqlite'
    new=db.with_suffix('.tmp.sqlite')
    c=sqlite3.connect(new)
    for table,rows in tables.items():
        if table=='references':table='citations'
        cols=list(rows[0])
        definition=','.join('"'+k+'" '+('REAL' if k in numeric else 'TEXT') for k in cols)
        c.execute('DROP TABLE IF EXISTS '+table)
        c.execute('CREATE TABLE '+table+'('+definition+')')
        c.executemany('INSERT INTO '+table+' VALUES('+','.join('?'*len(cols))+')',[tuple(r.values()) for r in rows])
        if '记录键' in cols:c.execute('CREATE INDEX idx_'+table+' ON '+table+'(记录键)')
    c.commit()
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    c.close()
    new.replace(db)
    obj=[g,sources,index(tables['observations']),index(tables['literature_links']),index(tables['references']),tables['literature'],tables['variants']]
    page=(root/'tools/template.html').read_text('utf-8').replace('__DATA__',json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    (root/'检索器.html').write_text(page,encoding='utf8')
    print({k:len(v) for k,v in tables.items()})
    print(collections.Counter(i['充油状态'] for i in g))
if __name__=='__main__':build()

