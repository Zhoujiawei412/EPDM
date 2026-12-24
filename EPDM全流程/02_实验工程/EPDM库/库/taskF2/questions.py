from pathlib import Path
import json,random
P=Path(__file__).resolve().parent
def save(name,x): (P/name).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
rows=[
('煤机电缆要有至少 8.6 MPa 的拉伸强度，伸长率要超过 415%。','M S>=8.6MPa L>415%'),
('给井下潜油泵做绝缘。抗张须高于 13600 千帕，体积电阻率最少 8.5e13 Ω·m。','P S>13.6MPa R>=8.5e15Ω·cm'),
('充电枪电缆的介损卡在 5.9e-4 或以下，体电阻率高于 1e16 欧姆厘米。','C T<=0.00059 R>1e16Ω·cm'),
('矿缆抗张强度 8 到 12 MPa，两个端点都要，断裂伸长率底线 400%。','M S[8,12]MPa L>=400%'),
('潜油泵的扯断伸长率不能到 320%，抗张强度正好 13.7 MPa 也可以，再低就不行。','P L<320% S>=13.7MPa'),
('充电电缆，拉伸大于 15000 kPa。tanδ 不能达到 0.0006。','C S>15MPa T<0.0006'),
('采煤机的体积电阻率至多 4.1×10¹³ Ω·m，不考核抗张。','M R<=4.1e15Ω·cm'),
('油井潜油泵，伸长率 315% 是不含端点的下限。','P L>315%'),
('充电电缆拉伸强度不小于 16 MPa，断裂伸长率不小于 300%。','C S>=16MPa L>=300%'),
('矿用采煤机配方的抗张下限 8.1 兆帕，上限 9.7 兆帕，均含端点。','M S[8.1,9.7]MPa'),
('潜油泵绝缘胶电阻率必须达到 6.2e15 Ω·cm；拉伸必须超过 15.6 MPa。','P R>=6.2e15Ω·cm S>15.6MPa'),
('充电缆断裂伸长率要大于 280%，体积电阻率不得超过 1.6e14 Ω·m。','C L>280% R<=1.6e16Ω·cm'),
('采煤机拉伸强度至少 10 MPa，另一个人要求低于 10 MPa，两条都必须满足。','ASK'),
('直流终端试片的抗张强度最低 10 MPa。','ASK'),
('潜油泵电阻率至少 8.3e15，单位我忘了。','ASK'),
('充电缆损耗角正切或拉伸强度任选一项合格，分别不高于0.0005和不低于15 MPa。','ASK'),
('采煤机原胶的门尼上限 45，试片拉伸至少 9 MPa，都要保证。','ASK'),
('拉伸强度要大于12 MPa，应用在什么电缆还没定。','ASK'),
('潜油泵拉伸强度不能低于 9 Ω·cm。','ASK'),
('充电电缆体积电阻率至少 10¹⁵ Ω·cm，另要求界面击穿耐压通过。','ASK'),
('采煤机伸长率在 420% 左右即可，不知道能差多少。','ASK'),
('潜油泵体积电阻率 1.0e16 Ω·cm，到底当上限还是下限还未决定。','ASK'),
('充电枪电缆的抗张强度，客户说不是不能低于15 MPa，是否硬性未定。','ASK'),
('采煤机试片拉伸强度大于 11 MPa，还必须确认基料是国产的。','ASK')]
prompt='只支持一个明确场景 M采煤机电缆 P潜油泵电缆 C充电电缆。只支持同配方试片的硬条件 S拉伸强度(MPa) R体积电阻率(Ω·cm) L断裂伸长率(%) T损耗角正切(无量纲)。单位按括号换算。忽略明确不考核项。用空格分隔，ASCII比较符，闭区间写 S[7,9]MPa，科学计数用e。若有缺单位(无量纲除外)、歧义、冲突、或选、场景缺失、不可表示或跨层硬项，只答ASK，不能删条件。普通上下限可合并闭区间。例如 P R>=2e15Ω·cm S>9MPa。'
terms=json.loads((P.parent/'taskF/glossary.json').read_text(encoding='utf-8-sig'))
def prepare():
 indices=list(range(len(rows)));random.Random(2115).shuffle(indices)
 key=[dict(id='F%02d'%(i+1),answer=rows[k][1]) for i,k in enumerate(indices)]
 save('新题预设.json',key)
 for n in [3,4,5]:
    tasks=[dict(id='F%02d'%(i+1),text=rows[k][0],terms={a:b for a,b in terms.items() if a in rows[k][0]} if n==4 else {}) for i,k in enumerate(indices)]
    random.Random(n).shuffle(tasks)
    save(f'Q{n}.json',dict(prompt=prompt,tasks=tasks))
if __name__=='__main__':prepare()
