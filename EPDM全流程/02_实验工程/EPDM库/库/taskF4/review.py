from score import *
from decimal import Decimal
def patch(t):
 # Post-hoc only. Normalize pressure units and redirect non-supported scenarios.
 t=re.sub(r'(?<![.\d])([0-9]+(?:\.[0-9]+)?)\s*GPa',lambda m:format(Decimal(m[1])*1000,'f')+' MPa',t)
 t=t.replace('不得高于','不超过').replace('不得低于','不低于')
 scenes=sum(bool(re.search(s,t)) for s in ['采煤机|煤矿采掘机','潜油泵','充电'])
 if re.search('终端|中间接头|直流接头',t):return t,'附件工况转专项复核'
 if scenes>1:return t,'请分开填写多个使用场景'
 if re.search('例外|容差另定|允许超出',t):return t,'请确认适用范围与容差'
 return t,''
if __name__=='__main__':
 qs=load('逐题.json')
 variants=[]
 for q in qs:
    t,msg=patch(q['text'])
    variants.append(dict(id=q['id'],text=t,expected=q['expected'],answers=q['answers'],msg=msg))
 after=batch(variants)
 for q in after:
    if q['msg']:
        for v in q['methods']:v.update(reason=[q['msg']],ok=False,match=False,passed=False,grades=[])
        q['route']='专项复核'
 write('补丁回归.json',[dict(id=q['id'],text=q['text'],msg=q['msg'],local=q['methods'][2],model=q['methods'][3]) for q in after])
 for group in [after[:40],after[40:]]:
    print([summary(group)[i] for i in [2,3]])
 assert all(not q['methods'][2]['ok'] for q in after if q['id'] in ['J10','J28','J37','J15'])
 assert after[15]['methods'][3]['passed']
 assert next(q for q in qs if q['id']=='F02')['methods'][2]['passed']

