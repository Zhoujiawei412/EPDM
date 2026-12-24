from pathlib import Path
import json,hashlib,random
R=Path(__file__).resolve().parent
def load(n):return json.loads((R/n).read_text(encoding='utf-8-sig'))
def write(n,v):(R/n).write_text(json.dumps(v,ensure_ascii=False,indent=1),encoding='utf8')
def sha(n):return hashlib.sha256((R/n).read_bytes()).hexdigest()
data="""采煤机电缆试片的拉伸强度下限8.4 MPa，上限10.6 MPa，含两端。|M S[8.4,10.6]MPa
充电电缆要求拉伸强度至少 15200 kPa，体积电阻率超过 1.2×10¹⁴ Ω·m。|C S>=15.2MPa R>1.2e16Ω·cm
潜油泵电缆，拉伸强度须大于13 MPa且小于15 MPa，端点均不收。|P S>13MPa S<15MPa
采煤机用线，断裂伸长率 390% 至 460%（包含边界）。|M L[390,460]%
充电电缆损耗角正切小于 0.65×10⁻³，另要求断裂伸长率至少 285%。|C T<0.00065 L>=285%
潜油泵电缆试片体积电阻率最低 0.86×10¹⁶ Ω·cm。|P R>=8.6e15Ω·cm
试片编号是 17 号，只查采煤机电缆，拉伸强度不得低于 8.8 MPa。|M S>=8.8MPa
充电电缆拉伸强度低于 17 MPa（不含 17），不考核伸长率。|C S<17MPa
潜油泵电缆断裂伸长率不少于 315%，拉伸强度大于 13500 kPa。|P L>=315% S>13.5MPa
采煤机电缆，体积电阻率不低于 4.8e13 Ω·m，断裂伸长率要超过 410%。|M R>=4.8e15Ω·cm L>410%
给充电枪电缆选料，tanδ 保持在 0.00052 到 0.00068 之间，两头都行。|C T[0.00052,0.00068]
给油井里的潜油泵选胶，抗张那项要求 14.1 MPa 或以上，拉断时的伸长率必须超过 300%。|P S>=14.1MPa L>300%
煤矿采掘机用的电缆，体电阻率卡在这数上不算过，要超过 5.5×10¹³ Ω·m。|M R>5.5e15Ω·cm
充电电缆体电阻率介于 1.1e16 和 1.8e16 Ω·cm，含两端。|C R[1.1e16,1.8e16]Ω·cm
潜油泵电缆的拉断时的伸长率大于 305% 且不得高于 360%。|P L>305% L<=360%
煤矿采掘机用的电缆，抗张那项顶多能到 10.2 MPa，伸长率不考核。|M S<=10.2MPa
充电电缆 tanδ 顶多能到 5.8×10⁻⁴，体电阻率下限是 9.8e15 Ω·cm。|C T<=5.8e-4 R>=9.8e15Ω·cm
给油井里的潜油泵选胶，体电阻率不得低于 8.4e15 Ω·cm，旧门槛 7e15 Ω·cm 作废。|P R>=8.4e15Ω·cm
采煤机电缆，抗张那项下限是 0.009 GPa。|M S>=9MPa
给充电枪电缆选料，拉伸强度须超过 15.1 MPa，断裂伸长率顶多能到 350%。|C S>15.1MPa L<=350%
采煤机电缆拉伸强度至少 9 MPa，体积电阻率至少 6×10¹⁵，后一个按原表单位。|ASK
潜油泵电缆拉伸强度大于14 MPa，同时还要小于或等于14000 kPa。|ASK
充电电缆拉伸强度不低于15 MPa，按附件二的老化指标也必须通过。|ASK
采煤机电缆断裂伸长率不小于 420%，但 A 类例外，样品类别未知。|ASK
潜油泵电缆体积电阻率高于 8e15 Ω·cm，拉伸强度 13 MPa，后者没标是上限还是下限。|ASK
采煤机电缆和充电电缆要共用一个料，拉伸强度至少 12 MPa。|ASK
充电电缆损耗角正切不高于 0.0006，试验频率必须 10 kHz。|ASK
潜油泵电缆拉伸强度高于 13.9 MPa，长期耐油也必须合格。|ASK
给充电枪电缆选料，tanδ 必须小于 0.0006 并且不得低于 6×10⁻⁴。|ASK
抗张那项下限是 12 MPa，电缆类型见上次订单。|ASK
给油井里的潜油泵选胶，体电阻率不低于 8e15 Ω·cm 或者抗张那项高于 14 MPa。|ASK
煤矿采掘机用的电缆，抗张那项不得低于 9 MPa，硫化时间也必须是 15 min。|ASK
给充电枪电缆选料，拉断时的伸长率下限是 300 MPa。|ASK
采煤机电缆的体电阻率超过 5e15 Ω·cm，供应商必须是上次那一家。|ASK
潜油泵的抗张那项大于 13 MPa，必须兼顾原胶门尼不高于 50。|ASK
充电电缆 tanδ 要低于 0.0006，但允许超出一点，容差另定。|ASK
直流中间接头用料在 50 ℃ 的击穿场强要高于 100 kV/mm。|ASK
高压直流终端的乙丙绝缘料，拉伸强度要超过 9 MPa。|ASK
直流接头的导热率必须超过 0.18 W/(m·K)，体电阻率也得满足附件要求。|ASK
终端与中间接头共用材料，拉伸强度下限是 10 MPa。|ASK"""
if __name__=='__main__':
 terms=load('../taskF/glossary.json')
 prompt=load('../taskF3/blind0.json')['prompt']+' 同一指标双边界可以分开写。可用 T[0.1,0.2] 或 R[1,2]Ω·cm。只支持给定的四项条件，未支持的试验工况也须追问。'
 rows=list(enumerate(data.splitlines()));random.Random(402).shuffle(rows)
 qs=[];gold={}
 for i,(j,v) in enumerate(rows):
    t,a=v.split('|');k=f'J{i+1:02}';gold[k]=dict(answer=a,attachment=j>=36)
    qs.append(dict(id=k,text=t))
 write('gold.json',gold)
 for i in range(2):
    random.Random(51+i).shuffle(qs)
    write(f'questions{i}.json',dict(prompt=prompt,tasks=[dict(q,terms={a:b for a,b in terms.items() if a in q['text']} if i else {}) for q in qs]))
 write('lock.json',{f:sha(f) for f in ['gold.json','questions0.json','questions1.json','plan.md','../taskF3/candidate.py','../taskF3/gate.py','../taskD/compiler.cjs','../taskD/D2快照.json','../taskF3/配对.npz']})
