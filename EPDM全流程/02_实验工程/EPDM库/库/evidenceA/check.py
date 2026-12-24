from pathlib import Path
import csv,subprocess,sys,hashlib
base=Path(__file__).resolve().parent
def read(name):
    with (base/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def hashes():return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in base.glob('*.csv')}
before=hashes()
subprocess.run([sys.executable,str(base/'build.py')],check=True)
assert before==hashes()
rows=read('观测台账')
ids={o['编号'] for o in rows}
assert len(ids)==len(rows)==2745
assert len(set(o['来源'] for o in rows)-set(o['来源'] for o in read('来源清单')))==0
assert all(o['指标'] in {m['字段'] for m in read('指标字典')} for o in rows)
assert sum(int(o['观测数']) for o in read('覆盖矩阵'))==sum(o['维度']!='元数据' for o in rows)
assert {x['编号'] for x in read('冲突清单')}<=ids
assert len({o['牌号键'] for o in rows if o['场景']=='直流终端'})==1
assert not any(o['层级'] in ('成缆','界面') for o in rows)
assert not any(o['用途']!='暂缓' and o['编号'].startswith('DB') for o in rows)
assert not any(o['指标']=='lambda' for o in rows)
assert len({r['牌号键'] for r in rows if r['来源']=='P'} & {r['牌号键'] for r in rows if r['来源']=='M'})==2
assert len({r['牌号键'] for r in rows if r['来源']=='D' and r['指标']=='strength'})==8
print('PASS',len(before),'CSV')
