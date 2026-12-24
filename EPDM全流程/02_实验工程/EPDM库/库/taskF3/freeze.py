from pathlib import Path
import hashlib,json,random
P=Path(__file__).parent
rows="""采煤机电缆拉伸强度至少 9.3 MPa|M S>=9.3MPa
潜油泵电缆体积电阻率高于 8×10¹⁵ Ω·cm|P R>8e15Ω·cm
充电电缆损耗角正切不超过 6×10⁻⁴|C T<=0.0006
采煤机电缆断裂伸长率大于 398%|M L>398%
潜油泵的拉伸强度要有 13 MPa 或以上。|P S>=13MPa
充电电缆体积电阻率至少 1.3e14 Ω·m|C R>=1.3e16Ω·cm
采煤机电缆拉伸强度限定在 8500 到 11000 kPa，两端都算|M S[8.5,11]MPa
充电电缆拉伸强度严格高于 14 MPa，断裂伸长率不低于 310%|C S>14MPa L>=310%
煤矿采掘机用的电缆，抗张那项怎么也得有 9.1 兆帕。|M S>=9.1MPa
给充电枪电缆选料，tanδ 顶多能到 0.00062。|C T<=0.00062
给油井里的潜油泵选胶，体电阻率下限是 9×10¹³ Ω·m。|P R>=9e15Ω·cm
采煤机电缆拉断时的伸长率怎么也得有 405%。|M L>=405%
充电电缆的体电阻率高于 10¹⁶ Ω·cm，tanδ 小于 7e-4|C R>1e16Ω·cm T<7e-4
潜油泵抗张那项须低于 15.2 MPa|P S<15.2MPa
给充电枪电缆选料，拉伸强度下限是 15700 kPa|C S>=15.7MPa
煤矿采掘机用的电缆，体电阻率要 5e15 Ω·cm 或以下。|M R<=5e15Ω·cm
电缆绝缘拉伸强度得超过 10 MPa，还在讨论用途|ASK
潜油泵体积电阻率高于 9e15，原表单位没写|ASK
充电电缆拉伸强度 16 MPa，客户没说往上还是往下|ASK
采煤机电缆断裂伸长率不小于 400% 或拉伸强度至少 10 MPa|ASK
潜油泵电缆拉伸强度超过 14000，按哪个单位不清楚|ASK
充电电缆损耗角正切要小于 0.0005，还必须满足热老化要求|ASK
采煤机电缆拉伸强度大于 11 MPa 且不高于 11 MPa|ASK
充电电缆体积电阻率高于 10¹⁵ MPa|ASK
煤矿采掘机用的电缆，抗张那项至少 9，没给单位|ASK
给充电枪电缆选料，tanδ 和断裂伸长率任选一项达标就行|ASK
给油井里的潜油泵选胶，体电阻率 8e15 Ω·cm，比较方向待定|ASK
拉断时的伸长率怎么也得有 320%，用途稍后通知|ASK
采煤机电缆的体电阻率至少 4e15 Ω·cm，门尼必须小于 50|ASK
充电电缆 tanδ 别超过 0.0006，抗张那项尽可能高，也必须达标，门槛未定|ASK
潜油泵电缆的抗张那项下限是 14%，就按这个单位|ASK
给充电枪电缆选料，体电阻率至少 10¹⁶ Ω·cm，也要低于 10¹⁶ Ω·cm|ASK"""
def save(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def sha(f):return hashlib.sha256((P/f).read_bytes()).hexdigest()
if __name__=='__main__':
 terms=json.loads((P/'../taskF/glossary.json').read_text(encoding='utf-8-sig'))
 prompt=json.loads((P/'../taskF2/Q3.json').read_text(encoding='utf8'))['prompt']
 r=rows.splitlines();random.Random(815).shuffle(r)
 key={};qs=[]
 for i,v in enumerate(r):
    t,a=v.split('|');k=f'H{i+1:02}';key[k]=a;qs.append(dict(id=k,text=t))
 save('key.json',key)
 for i in range(2):
    random.Random(911+i).shuffle(qs)
    save(f'blind{i}.json',dict(prompt=prompt,tasks=[dict(q,terms={k:v for k,v in terms.items() if k in q['text']} if i else {}) for q in qs]))
 save('lock.json',{f:sha(f) for f in ['gate.py','key.json','blind0.json','blind1.json','protocol.md']})
