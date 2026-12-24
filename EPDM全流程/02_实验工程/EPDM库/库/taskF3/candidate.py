"""Offline post-hoc prototype, independent of frozen experiment."""
from evaluate import *
import re
gloss=read('../taskF/glossary.json')
def draft(text):
 s=normalize(text)
 for k,v in gloss.items():s=s.replace(k,v)
 s=s.replace('充电枪电缆','充电电缆').replace('介损','损耗角正切')
 s=re.sub(r'(?:要有|要|卡在)?\s*(\d+(?:\.\d+)?(?:e[+-]?\d+)?\s*(?:[Mk]Pa|Ω·cm|Ω·m|%)?)\s*及以(上|下)',lambda m:('至少' if m[2]=='上' else '不超过')+m[1],s)
 c=l.parse_request(s)['card'];reasons=check(text,c)
 numbers=re.findall(r'(?<![\w.])[+-]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?|(?<=[\u4e00-\u9fff])\d+(?:\.\d+)?(?:[eE][+-]?\d+)?',s)
 if len(numbers)>sum(bool(r['value'])+bool(r['upper']) for r in c['rules']):reasons.append('存在未映射数值，请确认各边界')
 for term,m in [('损耗角正切','tan'),('拉伸强度','strength'),('断裂伸长率','elongation'),('体积电阻率','rho')]:
    if term in s and not any(r['metric']==m for r in c['rules']):reasons.append('指标未完整映射 '+term)
 return dict(original=text,normalized=s,card=c,questions=reasons)
def evaluate(texts):
 rows=list(map(draft,texts))
 eligible=[v for v in rows if not v['questions']]
 for v,o in zip(eligible,l.run([dict(card=v['card']) for v in eligible])):
    if o.get('error'):v['questions'].append(o['error'])
    else:v['grades']=o['out']
 return rows
if __name__=='__main__':
 if len(sys.argv)>1:print(json.dumps(evaluate(sys.argv[1:]),ensure_ascii=False,indent=1))
 else:
    qs=read('逐题.json');rows=evaluate([v['text'] for v in qs])
    for v,q in zip(rows,qs):
        v['id']=q['id'];v['strict']=not v['questions'] and key(v['card'])==key(parse(q['expected'],'')) and v['grades']==q['reference']
    save('事后回归.json',rows)
    for a,b in [(0,32),(32,56)]:
        print(sum(v['strict'] for v in rows[a:b]),[(q['id'],v.get('grades')) for q,v in zip(qs[a:b],rows[a:b]) if q['expected']=='ASK' and not v['questions']])
    for v in rows:
        if v['id'] in ['H07','F12','F01']:print(v)

