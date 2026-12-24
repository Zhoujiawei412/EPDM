"""Freeze A2 and verified B3 inputs into a portable C1 report."""
import sys,json,hashlib,subprocess
from datetime import datetime
from pathlib import Path
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent/'taskB'))
from query import search,parse,connect,closing,metrics,B,DB,condition
from bridge import version,digest

def read(p):return p.read_text(encoding='utf-8-sig')
def js(x):return json.dumps(x,ensure_ascii=False,allow_nan=False).replace('</','<\\/')
def verify(p):
    x=json.loads(read(p))
    if not x.get('card',{}).get('rules'):raise ValueError('请先在 B3 确认至少一条条件')
    if x!=search(x['card']):raise ValueError('B3 文件内容或版本已变，请重新查证')
    return x

def compile_case(title,x):
    card=x['card']
    h=x['handoff']
    rules=[]
    for i,r in enumerate(card['rules']):
        rules.append(dict(r,allowed=sorted({k for a in h['matrix'].values() for k in a[i]['hit']+a[i]['miss']})))
    reviews=[dict(grade=r['grade'],rule=r['rule'],status=r['status'],ids=[t['编号'] for t in r['records']]) for r in h['reviews']]
    return dict(title=title,card=card,rules=rules,reviews=reviews,unresolved=h['unresolved'],unknown=x['unknown'],joint=h['joint'],grades=list(h['matrix']))

def build(extra=None):
    with closing(connect()) as db:
        evidence={o['编号']:dict(o) for o in db.execute('select * from active order by 编号')}
        ids=list(evidence)
        for row in db.execute('select 编号 from differences'):
            for i in row[0].split(','):
                evidence[i]=dict(db.execute('select * from observations where 编号=?',(i,)).fetchone())
    cases=[]
    def add(name,q):
        card=parse(q)
        if not card['rules']:raise ValueError(q)
        cases.append(compile_case(name,search(card)))
    add('采煤机 · 同组探索','采煤机拉伸强度，体积电阻率')
    for key in ['矿缆','冲突','缺证','跨样品','偏好']:
        cases.append(compile_case('B3 · '+key,verify(B/('C输入_'+key+'.json'))))
    add('潜油泵 · 三项比较','潜油泵拉伸强度，电阻率，断裂伸长率')
    add('充电电缆 · 含介损','充电电缆拉伸强度，体积电阻率，断裂伸长率')
    add('中间接头 · 30℃','中间接头 4725P 30℃ 导热率')
    add('终端 · 30℃','直流终端 30℃ 低场区斜率，30℃ 高场区斜率')
    add('终端 · 原胶与场景缺口','直流终端必须非充油，门尼 ML(1+4)125℃不超过45，优先耐热老化，国产优先')
    add('原胶 · 明确零充油','必须零充油')
    add('原胶 · 门尼目标','门尼 ML(1+4)125℃目标45，优先非充油')
    add('原胶 · 门尼上限','门尼 ML(1+4)125℃≤45，优先非充油')
    if extra:cases.insert(0,compile_case('用户确认的 B3 查询',verify(extra)))
    for case in cases:
        for r in case['rules']:
            assert set(r['allowed'])<=set(ids)
    data=dict(version='C1.0',seed=20261214,trials=500,inputs=version,metrics=metrics,evidence=evidence,ids=ids,cases=cases)
    data['hash']=hashlib.sha256(js(data).encode()).hexdigest()
    data['engine']=digest(C/'engine.js')
    return data

if __name__=='__main__':
    if len(sys.argv)==2:
        sys.argv.append(str(Path(sys.argv[1]).with_name('C1_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.html')))
    if len(sys.argv) not in [1,3]:raise SystemExit('build.py [B3.json 新文件.html]')
    extra=Path(sys.argv[1]) if len(sys.argv)==3 else None
    data=build(extra)
    doc=read(C/'page.in').replace('/*ENGINE*/',read(C/'engine.js')).replace('/*DATA*/',js(data))
    if extra:
        out=Path(sys.argv[2])
        if out.suffix.lower()!='.html':raise ValueError('请指定新的 HTML 文件')
        with out.open('x',encoding='utf8') as f:f.write(doc)
        print(out.resolve())
    else:
        (C/'snapshot.json').write_text(js(data),encoding='utf8')
        (C/'任务C选型与审阅.html').write_text(doc,encoding='utf8')
        subprocess.run(['node','audit.cjs'],cwd=C,check=True)

