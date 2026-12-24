from pathlib import Path
import json,hashlib,shutil
P=Path(__file__).resolve().parent
titles="""第二批材料观测记录的场景分布
不同检索方式的摘要首条命中与库外返回情况
权重扰动下采煤机电缆候选材料的前三名入选频率
预置选型案例的候选材料证据状态分布
硬约束筛选对候选命中与违例数量的影响
三类中文问法的需求条件解析结果
单项核查预算与可行召回率的关系
F2各方法的条件解析与候选集合一致性
文献复核策略的整体召回率与来源等权召回率对比
F3各方法的严格通过与误放情况
成功率与复核成本加权的消融实验结果
F4加强规则与大语言模型的同题对照结果
七页预算下各文献复核策略的模拟结果
七页预算下各文献复核策略的实际复访回放结果
候选返回数量上限与可行召回率的关系
逐一移除文献来源后的召回率差异
不同复核策略的可行召回率随页数预算的变化
不同复核策略的唯一首位确认率随页数预算的变化
动态复核与静态复核的文献组合差异
直流终端局部峰值场强的网格收敛性
同轴圆柱有限元解与解析解的误差
电导率扰动下直流终端的局部峰值场强
不同EPDM交联方案的直流终端局部电场分布
不同温度下中间接头EPDM配方的电热性能联合筛选
不同温度下中间接头EPDM配方的直流特征击穿场强
不同温度下中间接头EPDM配方的导热率
不同条件确认路径的浏览器回放结果
本机需求解析与候选筛选的端到端回归结果""".splitlines()
a=json.loads((P.parent/'图表索引.json').read_text(encoding='utf8'))
assert len(set(titles))==len(a)==28
(P/'数据').mkdir(exist_ok=True)
for v,t in zip(a,titles):
 k=v['id'];v['title']=t
 src=P.parent/'figures'/(k+'.csv')
 shutil.copyfile(src,P/'数据'/(t+'.csv'))
 v['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 if k=='D01':v['limit']='同一牌号可跨案例重复出现，不能把各条形长度相加作为独立牌号总数。'
 if k=='T04':v['meaning']='四个区域使用相同几何和色标。EPDM、TAIC、TMPTMA、HAV2 方案的局部峰值依次为 11.615、8.762、6.730、5.758 kV/mm。'
 if k=='J01':v['meaning']='浅色区域表示特征击穿场强不低于 100 kV/mm 且导热率不低于 0.170 W/(m·K)。30、50、70 ℃ 分别有 5、1、0 个方案同时满足。50 ℃ 仅均质 20% 方案通过。'
 if k=='V01':v['subtitle']='分别在 F2、F3、F4 的 12、16、20 道数值题上，运行默认确认与采用存档模型草稿两条路径。'
(P/'索引.json').write_text(json.dumps(a,ensure_ascii=False,indent=1),encoding='utf8')
