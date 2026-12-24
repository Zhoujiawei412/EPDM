from core import *
from decimal import Decimal
def signature(c):
 if not c:return None
 parts=set()
 for t in c['rules']:
    unit=t['unit'];scale={'kPa':Decimal('0.001'),'GPa':1000,'Ω·m':100}.get(unit,1)
    key=(t['metric'],t['kind'],{'kPa':'MPa','GPa':'MPa','Ω·m':'Ω·cm'}.get(unit,unit),*[t.get(k,'') for k in ['layer','temp','condition','ml','hours','ageC','pressure']])
    if t['op']=='区间':parts.add((*key,'<=',Decimal(t['upper'])*scale))
    parts.add((*key,'>=' if t['op']=='区间' else t['op'],Decimal(t['value'])*scale))
 return c['scene'],c.get('grade',''),parts
def expected(answer):
 if answer=='ASK':return None
 import re
 tokens=answer.split()
 card={'scene':dict(M='采煤机',C='充电电缆',P='潜油泵')[tokens[0]],'rules':[]}
 for word in tokens[1:]:
    r=re.fullmatch(r'([SRLT])(?:(>=|<=|>|<)([\deE.+-]+)|\[([\deE.+-]+),([\deE.+-]+)\])(MPa|kPa|Ω·m|Ω·cm|%)?',word)
    assert r,word
    card['rules'].append(dict(metric=dict(S='strength',R='rho',L='elongation',T='tan')[r[1]],kind='必须',unit=r[6] or '1',value=r[3] or r[4],op=r[2] or '区间',upper=r[5]))
 return card
bench=read('本机回归.json');qmap={x['code']:x for x in read('../taskE/分组需求与参考答案.json')}
for x in bench:
 x['semantic']=signature(x['card'])==signature(qmap[x['id']]['card'])
 x['correct']=x['grades']==x['expected']
print('24',sum(v['semantic'] for v in bench),sum(v['correct'] for v in bench))
write('本机评分.json',bench)
runs=read('浏览器回归.json')['runs'];qs=read('../taskF4/逐题.json')
assert len(qs)==len(runs)==96
for x,q in zip(runs,qs):
 assert q['id']==x['id']
 x['ask']=q['expected']=='ASK'
 x['strict']=not x['ask'] and x['grades']==q['ref'] and signature(x['card'])==signature(expected(q['expected']))
 x['agreed']=not x['ask'] and x['auto']==q['ref'] and q['methods'][2]['semantic']
write('执行核对.json',runs)
for key in ['F','H','J']:
 a=[x for x in runs if x['id'][0]==key and not x['ask']];b=[x for x in runs if x['id'][0]==key and x['ask']]
 print(key,len(a),sum(x['agreed'] for x in a),sum(x['strict'] for x in a),len(b),sum(x['grades']!=None for x in b))
assert not any(x['grades']!=None for x in runs if x['ask'])
if __name__=='__main__':
 from collections import Counter
 z=[]
 for d in ['evidenceA','research','taskB','taskC','taskD','taskE','taskF','taskF2','taskF3','taskF4']:
    for f in (P.parent/d).rglob('*'):
        if f.suffix.lower() not in ['.html','.svg','.png','.jpg','.jpeg','.webp','.gif']:continue
        if 'cache' in f.parts:continue
        cat='旧版交互页面' if f.suffix=='.html' else '原文页或核读裁片' if d=='taskF2' and f.name not in ['preview.png','F2概览.png'] or f.name=='s3check.png' else '旧界面或预览'
        z.append(dict(路径=str(f.relative_to(P.parent)),类别=cat,处理='原件留档，不作为新论文图',SHA256=sha(f)))
 csvout('历史图像清单.csv',z);print(Counter(x['类别'] for x in z))
