"""Post hoc fail-closed experiment for numerical two-property questions only."""
from make import *
import re
def suspect(t,card):
    reasons=[]
    if not card['scene']:reasons.append('场景未定位')
    nums=re.findall(r'\d+(?:\.\d+)?(?:e[+-]?\d+)?',re.sub(r'×10[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+','',t),re.I)
    count=sum(2 if r['op']=='区间' else 1 if r['value'] else 0 for r in card['rules'])
    if len(nums)!=count:reasons.append('数值未完整映射')
    if any(r['op']=='查值' for r in card['rules']) and nums:reasons.append('查值与门槛混用')
    if re.search('别低于|不接受|不能刚好|等于也算|本身不合格|不设门槛',t):reasons.append('边界或否定需确认')
    if not card['rules'] or card['questions']:reasons.append('存在追问')
    return reasons
if __name__=='__main__':
 rows=load(P/'解析逐句.json');out=[]
 for i in range(0,len(rows),3):
    native,lex,gpt=rows[i:i+3]
    reasons=suspect(lex['text'],lex['card'])
    a=gpt if reasons else lex
    out.append(dict(text=lex['text'],style=lex['style'],reasons=reasons,manual=bool(reasons),wrongAuto=bool(not reasons and not lex['exact']),routeExact=a['exact'],unrouted=lex['exact'],routeSet=a['setOK']))
 save('事后路由.json',out)
 for s in ['标准','口语','迁移']:
    print(s,[sum(r[t] for r in out if r['style']==s) for t in ['manual','wrongAuto','routeExact','routeSet']])

