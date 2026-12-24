from pathlib import Path
import sqlite3,json,hashlib,csv,sys
base=Path(__file__).resolve().parent
root=base.parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def freeze():
    with sqlite3.connect((root/'data/epdm.db').as_uri()+'?mode=ro',uri=True) as db:
        db.row_factory=sqlite3.Row
        db.execute('BEGIN')
        d={t:list(map(dict,db.execute('select * from '+t+' order by id'))) for t in ('source','grade','observation')}
    for f in ['mine','pump','results/terminal','results/grade_holdout','results/predictions']:
        d[f]=read(root/'research'/(f+'.csv'))
    paths=[*root.glob('research/*.py'),*root.glob('epdm/*.py'),root/'workbook.mjs',root/'data/epdm.db']
    paths += [p for p in (root.parents[1]/'EPDM文献').rglob('*.pdf') if any(k in p.name for k in ('采煤机','潜油泵','Li 等 - 2022','Li 等 - 2019'))]
    d['sha256']={str(p.relative_to(root.parents[1])):sha(p) for p in paths}
    with (base/'snapshot.json').open('x',encoding='utf8') as f:json.dump(d,f,ensure_ascii=False,indent=1)
if __name__=='__main__':freeze()
