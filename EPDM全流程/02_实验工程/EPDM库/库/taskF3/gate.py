"""F3 local proposal. Never alter source strings or D2."""
import re,unicodedata
def normalize(t):
 t=re.sub(r'10([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]+)',lambda m:'10^'+unicodedata.normalize('NFKC',m[1]),t)
 t=t.replace('−','-').replace('·10^','×10^')
 t=re.sub(r'(\d)\s*[×x*]\s*10\s*\^\s*([+-]?\d+)',r'\1e\2',t)
 t=re.sub(r'(?<![\d.])10\s*\^\s*([+-]?\d+)',r'1e\1',t)
 return re.sub(r'(?<=[0-9a-zA-ZΩ%])\s*或(以上|以下)(?=[，,。、；;\s]|$)',r'及\1',t)
def check(t,c):
 z=normalize(t)
 reasons=list(c['questions'])
 if not c['scene']:reasons.append('请指定用途')
 if not c['rules']:reasons.append('缺少可执行条件')
 if re.search('未定|没定|没想好|不确定|不清楚|还在讨论|忘了|未决定|待定|没写|没说|没给|不知道|不记得|或|任选|二选一|不是不|不能不',z):reasons.append('需确认含义或逻辑')
 for r in c['rules']:
    if not r['value'] or r['op'] in ['查值','目标','']:reasons.append('确认比较方向和数值')
    u={'rho':r'Ω\s*[·.]?\s*(?:cm|m)|欧姆(?:厘米|米)','strength':r'[kM]Pa|兆帕|千帕','elongation':r'%|％'}.get(r['metric'])
    if u and not re.search(u,z,re.I):reasons.append('请确认单位')
 return list(dict.fromkeys(reasons))


