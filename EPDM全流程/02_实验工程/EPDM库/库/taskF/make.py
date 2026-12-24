import json,random,hashlib
from pathlib import Path
from decimal import Decimal as N
P=Path(__file__).resolve().parent
E=P.parent/'taskE'
D=P.parent/'taskD'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(f,v): (P/f).write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
data=load(E/'独立证据表.json')
snap=load(D/'D2快照.json')
scene={'M':'采煤机','P':'潜油泵','C':'充电电缆'}
met={'S':'strength','R':'rho','L':'elongation','T':'tan'}
def generate():
 a=random.Random(261215)
 tasks=[];tables=[];key=[]
 for src in scene:
  pairs=['SR','SL','RL','ST' if src=='C' else 'LS']
  for pos,pair in enumerate(pairs):
   k=len(key)+1
   values=[list(v['values'][met[m]] for v in data[src].values()) for m in pair]
   spec=[];canonical=[];loose=[]
   for j,m in enumerate(pair):
    v=sorted(set(map(N,values[j])))
    n=a.choice(v[1:-1]) if len(v)>2 else v[0]
    op=a.choice(['>=','<=','>','<'])
    unit={'S':'MPa','R':'Ω·cm','L':'%','T':'1'}[m]
    symbol={'<=':'≤','>=':'≥','<':'<','>':'>'}[op]
    word={'<=':'最多','>=':'至少','<':'小于','>':'大于'}[op]
    alt={'<=':'顶多能到','>=':'怎么也得有','<':'到这个数就不收，须低于','>':'卡在这数上不算过，要超过'}[op]
    name={'S':'拉伸强度','R':'体积电阻率','L':'断裂伸长率','T':'损耗角正切'}[m]
    other={'S':'抗张那项','R':'体电阻率','L':'拉断时的伸长率','T':'tanδ'}[m]
    value=str(n.normalize()).lower()
    if m=='L':value=str(int(n))
    spec.append([m,op,value,unit])
    canonical.append(name+symbol+value+(unit if m!='T' else ''))
    conv={'S':(str(int(n*1000)),'千帕'),'L':(value,'%'),'R':(str((n/100).normalize()).lower(),'Ω·m'),'T':(value,'')}[m]
    loose.append(other+alt+''.join(conv))
   loose[0]=loose[0].replace('怎么也得有','下限是')
   names={'M':'煤矿采掘机用的电缆','P':'给油井里的潜油泵选胶','C':'给充电枪电缆选料'}
   for kind,text in [('标准',scene[src]+'，'+'，'.join(canonical)),('口语',names[src]+'。'+'；'.join(loose[::-1]))]:
    tasks.append(dict(pair=k,kind=kind,text=text))
   rows=list(data[src].items());a.shuffle(rows)
   visible=[];names=[]
   for g,z in rows:
    names.append(g);visible.append([z['values'][met[m]] if a.random()>.28 else '?' for m in pair])
   tables.append([k,pair,[p[1]+p[2] for p in spec],visible])
   key.append(dict(src=src,spec=spec,names=names))
 a.shuffle(tasks)
 save('输入.json',dict(texts=[q['text'] for q in tasks],tables=tables))
 save('设计键.json',dict(key=key,order=[[q['pair'],q['kind']] for q in tasks]))
if __name__=='__main__':generate()
