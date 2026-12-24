from reference import *
q=load(P/'分组需求与参考答案.json')
rows=[]
for t in q:
    for j,s in enumerate(t['texts']):
        rows.append(dict(id=t['code']+'-'+str(j+1),text=s))
save('模型对照无答案输入.json',dict(scope='历史回放题，仅供配对实验，不得当作新盲测。',items=rows))
template={'组号':None,'来源文献族':None,'牌号别名组':None,'题目与同义改写':[],'分区':None,'场景':None,'条件':[],'是否应澄清':None,'硬条件证据':[{'样品键':None,'条件序号':None,'试验工况':None,'原文定位':None,'原值与倍率':None,'判定':None}],'满足':None,'违反':None,'待核':None,'无答案':None,'核对人':None,'复核人':None,'争议解决记录':None}
save('外部复核空表.json',template)
print(len(rows))
