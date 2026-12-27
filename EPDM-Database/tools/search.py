"""按厂家、牌号、油量、性能或用途搜索。"""
from pathlib import Path
import sqlite3, argparse, json
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('text',nargs='*',help='关键词，多个条件同时满足')
for name in ['supplier','oil','diene','ml']:
    p.add_argument('--'+name)
for name in ['temp','phr','min-mu','max-mu']:
    p.add_argument('--'+name,type=float)
p.add_argument('--detail',action='store_true')
a=p.parse_args()
db=Path(__file__).resolve().parents[1]/'epdm.sqlite'
c=sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)
c.row_factory=sqlite3.Row
clauses=['1']
args=[]
for name,k,op in [('supplier','厂家','='),('oil','充油状态','='),('diene','第三单体','='),('ml','ML 程序','='),('temp','温度 ℃','='),('phr','原报 phr','='),('min_mu','门尼 MU','>='),('max_mu','门尼 MU','<=')]:
    if getattr(a,name) is not None:
        clauses.append(f'"{k}" {op} ? COLLATE NOCASE')
        args.append(getattr(a,name))
def clean(s):return ''.join(s.casefold().split()).replace('-','')
for row in c.execute('SELECT * FROM grades WHERE '+' AND '.join(clauses),args):
    r=dict(row)
    vals=clean(' '.join(str(x) for x in row if x is not None))
    if not all(clean(x) in vals for x in a.text):continue
    if a.detail:
        for t in ['observations','citations','literature_links']:
            r[t]=[dict(z) for z in c.execute('SELECT * FROM '+t+' WHERE 记录键=?',(row['记录键'],))]
        r['sources']=[dict(c.execute('SELECT * FROM sources WHERE 编号=?',(n,)).fetchone()) for n in r['来源编号'].split(' | ')]
        print(json.dumps(r,ensure_ascii=False))
    else:
        print('\t'.join(str(r[f]) if r[f]!=None else '—' for f in ['厂家','牌号','充油状态','原报 phr','原报 wt%','第三单体','门尼 MU','ML 程序','温度 ℃']))
c.close()
