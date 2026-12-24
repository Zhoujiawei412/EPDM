"""Only reads logged measurements, simulation records and published transcriptions."""
from core import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt,numpy as np
from matplotlib import font_manager as fm
from matplotlib.backends.backend_pdf import PdfPages
from collections import Counter
from html import escape
fpath='C:/Windows/Fonts/msyh.ttc'
fm.fontManager.addfont(fpath)
mpl.rcParams.update({'font.family':fm.FontProperties(fname=fpath).get_name(),'axes.unicode_minus':False,'pdf.fonttype':42,'svg.fonttype':'path','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#bacad3','ytick.color':'#35536a','xtick.color':'#35536a','axes.labelcolor':'#274660','text.color':'#183448','axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0})
C=['#087c79','#345c99','#ca622f','#795598','#8f6931','#628993']
folder=P/'figures';folder.mkdir(exist_ok=True);catalog=[]
pdf=PdfPages(P/'研究图集.pdf')
def make(key,title,sub,h=5.25,left=.23):
 global fig,ax,meta
 meta=dict(id=key,title=title,subtitle=sub)
 fig,ax=plt.subplots(figsize=(10,h))
 fig.subplots_adjust(left=left,right=.95,bottom=.85/h,top=1-1.16/h)
 fig.text(.04,1-.24/h,key,fontsize=12,color=C[0],weight='bold',va='top')
 fig.text(.125,1-.17/h,title,fontsize=17,weight='bold',va='top')
 fig.text(.04,1-.66/h,sub,fontsize=10.5,va='top',color='#506577')
def finish(data,source,kind,meaning,limit):
 key=meta['id'];meta.update(source=source,kind=kind,meaning=meaning,limit=limit)
 fig.text(.04,.12/fig.get_figheight(),kind+'   /   '+limit,fontsize=9.5,color='#536a7c',va='bottom')
 if not all(np.isfinite(v) for r in data for v in r.values() if isinstance(v,(float,int))):raise ValueError(key)
 csvout('figures/'+key+'.csv',data)
 fig.canvas.draw()
 for t in fig.findobj(mpl.text.Text):
    if t.get_text() and t.get_visible():
        box=t.get_window_extent(fig.canvas.get_renderer())
        if box.width and (box.x0<-2 or box.x1>fig.bbox.width+2 or box.y0<-2 or box.y1>fig.bbox.height+2):print('check',key,t.get_text())
 for ext in ['png','svg','pdf']:fig.savefig(folder/(key+'.'+ext),dpi=300,facecolor='white')
 pdf.savefig(fig);plt.close(fig);catalog.append(meta.copy())
def bar(key,title,sub,labels,series,unit,source,kind,meaning,limit,dec=0,left=.23,cap=None):
 n=len(labels);m=len(series);make(key,title,sub,max(5.1,2.55+n*(.38 if m==1 else .57)),left)
 y=np.arange(n);height=.69/m;data=[dict(类别=l) for l in labels]
 end=max(max(v) for v in series.values());end=max(end,cap or 0.001)
 for j,(name,v) in enumerate(series.items()):
    pos=y+(j-(m-1)/2)*height
    ax.barh(pos,v,height*.87,color=C[j],label=name)
    for i,a in enumerate(v):
        data[i][name]=a;ax.text(a+end*.014,pos[i],f'{a:.{dec}f}',va='center',fontsize=9.7)
 ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,end*1.14);ax.set_xticks([t for t in ax.get_xticks() if 0<=t<=end*1.1 and (end<1 or dec or float(t).is_integer())]);ax.set_xlabel(unit);ax.grid(axis='x',color='#e1ebee')
 if m>1:ax.legend(loc='lower right',bbox_to_anchor=(1,1),ncol=m,frameon=False,fontsize=10,borderaxespad=0)
 finish(data,source,kind,meaning,limit)
def lines(key,title,sub,x,series,xlab,ylab,source,kind,meaning,limit,ylim=None):
 make(key,title,sub,5.55,.11);fig.subplots_adjust(right=.77)
 data=[{xlab:a} for a in x]
 for i,(name,v) in enumerate(series.items()):
    ax.plot(x,v,color=C[i],lw=2,marker='os^DXv'[i],ls=['-','--','-.',':','-','--'][i],ms=5,label=name)
    for j,a in enumerate(v):data[j][name+' '+ylab]=a
 ax.set_xticks(x);ax.set_xlabel(xlab);ax.set_ylabel(ylab);ax.grid(axis='y',color='#dce6ed');ax.legend(loc='center left',bbox_to_anchor=(1,.5),frameon=False)
 if ylim:ax.set_ylim(*ylim)
 finish(data,source,kind,meaning,limit)
A='evidenceA/batch2/第二批观测.csv'
a=Counter(x['场景'] for x in csvin('../'+A))
bar('A01','第二批材料观测的场景分布',f'逐行统计，共 {sum(a.values())} 条。相同材料在不同指标和温度下可贡献多行。',[k for k,v in a.most_common()],{'观测行数':[v for k,v in a.most_common()]},'观测记录（条）',A,'数据库统计','高压绝缘复合试片与商品原胶的记录集中，直流附件数据应单独核对。','计数包括采集台账中的记录，不能据此推断可推荐的独立牌号数。')
B='taskB/B3实验记录.json';r=read('../'+B)
bar('B01','检索扩展对摘要首条命中的影响','20 条有摘要目标的查询，另有 8 条库外查询。两类计数的分母不同。',r['columns'][2:6],{'目标一致':[sum(x[1]!=None and x[1]==x[j] for x in r['rows']) for j in range(2,6)],'库外仍返回摘要':[sum(x[1]==None and x[j]!=None for x in r['rows']) for j in range(2,6)]},'查询数（条）',B,'历史程序实验','扩展混合在目标集命中 20 条，库外仍有 3 条返回摘要，应保留范围提示。','首条摘要与目标一致，不代表材料满足硬条件。')
s='taskC/C1实验与复算.json';x=read('../'+s)['cases'][0]
bar('C01','采煤机案例的前 3 名稳定性','按基准名次排列。对每项累计进入前 3 名的次数，再除以 500 次试验。',[v['grade'].split('|')[-1] for v in x['rows']],{'进入前三比例（%）':[100*v['top']/x['trials'] for v in x['rows']]},'进入前 3 名的比例（%）',s,'权重扰动模拟','基准第三名 KEP 510 进入前三的频率高于第二名 3112PM，说明单次名次与稳定性并不相同。','同一组试片的排序敏感性，不能代表产品可靠性。',1)
s='taskD/D2验收.json';rows=read('../'+s)['stats']
make('D01','D2 预置案例的证据状态','同一牌号可出现在多个案例中。条形总长为该案例返回的记录数。',8.9,.29)
left=np.zeros(len(rows));data=[]
for j,name in enumerate(['逐项有据','科研待核','排除']):
 vals=np.array([v['states'][j] for v in rows]);ax.barh(range(len(rows)),vals,left=left,label=name,color=[C[0],'#9aabb9',C[2]][j])
 for i,x in enumerate(vals):
    if x>=3:ax.text(left[i]+x/2,i,str(x),ha='center',va='center',color='white',fontsize=9)
 left+=vals
for i,r in enumerate(rows):
 assert r['rows']==left[i];ax.text(left[i]+.6,i,str(r['rows']),va='center',fontsize=9)
 data.append(dict(案例=r['name'],逐项有据=r['states'][0],科研待核=r['states'][1],排除=r['states'][2]))
ax.set_yticks(range(len(rows)),[v['name'] for v in rows],fontsize=10);ax.invert_yaxis();ax.set_xlim(0,max(left)*1.11);ax.legend(ncol=3,bbox_to_anchor=(1,1),loc='lower right',frameon=False);ax.set_xlabel('候选记录（条）')
finish(data,s,'历史验收','证据不足与明确违反在多个案例中的分布不同，应分别报告。','末端数字为总计，细分数量见同名 CSV。')
s='taskE/评价汇总.json';x=read('../'+s)['curves']
bar('E01','先执行硬约束对返回结果的影响','每个问题最多返回 3 项。12 个去重问题，共 23 个符合条件的组合。',list(x),{'命中':[v[2]['hit'] for v in x.values()],'违反硬条件':[v[2]['bad'] for v in x.values()]},'问题与候选组合数（个）',s,'历史程序实验','仅加权与仅理想点均有违例。硬筛后的两种排序在此返回上限下都命中 21 项。','观察到零违例不表示真实使用风险为零。')
s='taskF/语言汇总.json';x=read('../'+s)['summary']
bar('F01','三类问法的条件解析结果','每种问法各 12 句。分别核对场景、方向、数值和单位。',['标准','口语','迁移'],{m:[v['exact'] for v in x if v['method']==m] for m in ['D2','词表+D2','会话GPT']},'条件全对（句）',s,'开发集回放','口语层的词表规则能覆盖本组表达，但迁移层只命中两句。','同题改写相互关联，不能作为独立外测。')
s='taskF/补证汇总.json';x=read('../'+s)['all']['50%']
lines('F02','单项核查预算与可行召回','固定 50% 遮蔽情形，每个问题最多核查 3 个缺失单元。',[0,1,2,3],{k:[100*r['hit']/r['need'] for r in v] for k,v in x.items()},'每题核查单元上限（个）','可行召回率（%）',s,'配对遮蔽模拟','复核次数增加时，少缺项优先在 3 次上限达到约 84.1%。','单元核查与整篇文献复核的成本口径不同。',(0,100))
s='taskF2/模型核验.json';x=read('../'+s)['new'][:4]
bar('F03','F2 条件解析与执行结果分开计分','12 条数值需求。集合一致要求成功执行；两项指标分别计算。',[q['method'] for q in x],{'条件全对':[q['numeric'] for q in x],'集合一致':[q['sets'] for q in x]},'题数（条）',s,'历史模型回放','规则可能漏掉条件却返回相同集合，模型也可能正确解析后被编译器拦截。','F2 采用当时的结构评分，未按 F4 语义口径重算。')
s='taskF2/文献实验.json';d=read('../'+s);x=[v for v in d['rows'] if v['mode']=='50%' and v['cost']=='簇' and v['budget']==2]
den=read('../taskF2/验收.json')['sourceFeasible']
bar('F04','按来源等权后，大表带来的收益缩小','50% 遮蔽，最多复核 2 份资料。7 个来源各占相同权重时，小表的影响增加。',[v['policy'] for v in x],{'整体召回':[100*v['hit']/v['den'] for v in x],'来源等权':[100*np.mean(np.array(v['bydoc'])/den)/d['reps'] for v in x]},'召回率（%）',s+' + taskF2/验收.json','配对遮蔽模拟','最多补项相对随机的整体优势约 21.31 个百分点，来源等权后仅约 0.85 个百分点。','等权针对文献来源，并非按用户或企业样本加权。',2,cap=100)
s='taskF3/语言.json';x=read('../'+s)['新题']
bar('F05','F3 新题的严格通过与误放','16 道数值题和 16 道需追问题。严格通过同时要求结构正确与集合一致。',[q['method'] for q in x],{'严格通过':[q['strict'] for q in x],'误放候选':[q['leak'] for q in x]},'题数（条）',s,'历史合成题实测','本地规则的追问误放减少，但严格通过仍低于两条模型路径。','数据来自合成问句，不能外推真实准确率。',left=.26)
s='taskF3/消融.json';a=read('../'+s);x=[t for t in a if t['budget']==5]
bar('F06','成功率与成本权重的贡献','主实验 5 页上限。固定预计恢复数量的计算，只调整权重。',[t['method'] for t in x],{'可行召回':[t['recall'] for t in x],'首位确认':[t['cert'] for t in x]},'比例（%）',s,'追加消融模拟','仅按成本加权和联合加权结果相同，不能把联合表现全部归因于成功率。','成功率为压力测试假设，首位只按首个硬条件的有利方向比较。',2,cap=100)
s='taskF4/语言.json';x=read('../'+s)['新题']
bar('F07','F4 加强规则与模型的同题对照','20 条数值题。联合通过要求语义等价、执行成功且候选集合正确。',[v['method'] for v in x],{'语义正确':[v['semantic'] for v in x],'联合通过':[v['passed'] for v in x]},'题数（条）',s,'历史合成题实测','直接 GPT 与词表 GPT 均读对全部数值题，GPa 单位校验导致一题执行失败。','采用冻结评分，事后补丁未计入。',left=.26)
s='taskF4/动态策略.json';a=read('../'+s)
for key,scene in [('F08','主实验'),('F09','复访')]:
 x=[t for t in a if t['scene']==scene and not t['drop'] and t['budget']==7]
 bar(key,'7 页预算下的策略表现 · '+scene,'200 次配对遮蔽。'+('成功率由实验设定。' if scene=='主实验' else '本轮获取状态固定，复用同一次网络结果。'),[t['method'] for t in x],{'可行召回':[t['recall'] for t in x],'首位确认':[t['cert'] for t in x]},'比例（%）',s,'历史回顾模拟','静态与动态竞争的首位确认率相同，动态重排未体现稳定优势。' if scene=='主实验' else '在这一次访问结果下，背包方案的首位确认率下降，保留组合更稳妥。','相同的是预算上限，实际使用的页数可能不同。',2,cap=100)

s='taskE/评价汇总.json';a=read('../'+s)['curves']
lines('E02','返回数量上限与可行召回','12 个去重问题。同一套正确需求卡，改变最多返回的候选数量。',list(range(1,10)),{n:[100*v['hit']/v['need'] for v in a[n]] for n in ['仅加权','仅理想点','硬筛加权']},'返回数量上限 K','可行召回率（%）',s,'历史程序实验','硬筛加权在 K=3 找回 21/23，K=5 找回 23/23。三个硬筛路径的召回曲线重合，只画一条。','K=3 为原主观察点，K=5 为事后观察。',(0,105))
s='taskF3/策略.json';a=[r for r in read('../'+s) if r['scene']=='主实验']
bar('F10','移除单份资料后的召回差','3 页上限。每次去掉一份资料并重算分母。正值表示预计恢复高于随机策略。',[r['drop'] for r in a if r['drop'] and r['method']=='预计恢复'],{'召回差（百分点）':[r['delta'] for r in a if r['drop'] and r['method']=='预计恢复']},'相对随机的召回差（百分点）',s,'删源敏感性分析','删除 ENEOS 大表 E 后优势最小。M、P、C 对应三种电缆试片，Z 对应接头，S1 和 S2 为住友数据表。','留出来源改变了候选集合，并非新来源上的预测结果。',2)
lines('F11','按页复核的预算敏感性','50% 遮蔽，Z 需 4 页。对比按可恢复项次排序与考虑文献成本的方案。',list(range(11)),{m:[v['recall'] for v in a if not v['drop'] and v['method']==m] for m in ['随机','最多补项','预计恢复','来源均衡']},'目标页预算上限（页）','可行召回率（%）',s,'历史配对模拟','最多补项在 5 页上限的表现低于 4 页。允许重选文献时，增加一页可能改变原有组合。','独立复核成本按目标页数代替，未测人工工时。',(0,100))
s='taskF4/动态策略.json';a=[v for v in read('../'+s) if not v['drop'] and v['scene']=='主实验']
lines('F12','预算与唯一首位确认率','每个预算使用相同的 200 组遮蔽和获取抽样。静态与动态竞争结果接近。',list(range(11)),{m:[v['cert'] for v in a if v['method']==m] for m in ['静态竞争','预算背包','保留组合','动态竞争']},'目标页预算上限（页）','首位确认率（%）',s,'历史配对模拟','首位确认分母为完整数据中 16 个有唯一首位的问题。预算背包在 7 页时以恢复数量为目标，未优化首位确认。','首位由首硬项的方向决定，不能代替全部指标综合排名。',(0,100))
bar('F13','动态复核真正改变了多少次文献组合','按静态竞争与动态竞争最终选中的来源集合比较，忽略选择次序。',[str(r['budget'])+' 页' for r in a if r['method']=='动态竞争'],{'组合改变次数':[r['changed'] for r in a if r['method']=='动态竞争']},'组合改变次数（每档 200 次）',s,'历史配对模拟','在 5 页上限时改变 7 次，7 页时改变 1 次。反馈机会少，难以支持复杂策略稳定占优的判断。','改变组合未必提高召回率。')

x=read('附件.json')
s='taskF5/有限元复算.csv';a=csvin('有限元复算.csv')
lines('T01','终端局部峰值场强的网格复算','200 kV 等温轴对称模型。相同几何、相同取样区，改变网格参数 n。',[5,10,20,30,40],{v['name']:[float(t['peak_kV_mm']) for t in a if t['material']==v['name']] for v in x['terminal']},'网格参数 n','局部峰值场强（kV/mm）',s,'本轮有限元计算','不同网格下四个方案的次序一致。对比 n=20 与 40，各方案相对变化均小于 0.20%。','局部电场大小不能直接替代耐压或寿命指标。')
a=csvin('解析解校验.csv')
make('T02','已知解析解的同轴圆柱校验','导电率相同，内外半径为 21 和 105 mm，电势差为 200 kV。',5.55,.11)
ax.set_position([.11,.18,.36,.56]);ax2=fig.add_axes([.61,.18,.34,.56])
for j,(key,name) in enumerate([('max_abs_kV','截面节点最大电势误差（kV）'),('field_RMS_percent','场强相对均方根误差（%）')]):
 z=[float(t[key]) for t in a];u=[int(t['n']) for t in a];p=[ax,ax2][j]
 p.plot(u,z,'o-',color=C[j],lw=2.3);p.set_xticks(u);p.set_ylim(0,max(z)*1.2);p.set_xlim(2,44);p.grid(axis='y',color='#e1ebee');p.set_title(name,fontsize=12);p.set_xlabel('网格参数 n')
 for m,n in zip(u,z):p.annotate(f'{n:.3f}',(m,n),xytext=(11 if m==10 else 0,8),textcoords='offset points',ha='center',fontsize=9)
finish(a,'taskF5/解析解校验.csv','本轮数值校验','网格从 400 加密到 25,600 个三角形，场强相对均方根误差由 2.920% 降到 0.363%。','验证求解器在均匀圆柱中的表现，不验证真实终端几何。')
bar('T03','电导率扰动下的终端局部峰值场强','以 50 ℃、10 kV/mm 图读电导率为基准，单独调整各 EPDM 方案。',[t['name'] for t in x['terminal']],{label:[v['peaks'][i] for v in x['terminal']] for i,label in enumerate(['降低 10%','基准','提高 10%'])},'峰值场强（kV/mm）','taskF4/附件演示.json','既有有限元敏感性计算','TMPTMA 提高 10% 和 HAV2 降低 10% 的端点电导率相同，对应峰值均约 6.255 kV/mm。','扰动为敏感性假设，原文 HVA2 与 HAV2 混用，沿用项目键。',3)
import terminal as fe
import matplotlib.tri as mtri
make('T04','终端模型的电场空间分布','共同色标。图中仅显示 r > 37 mm、40 ≤ z ≤ 100 mm 取样区内的 EPDM 单元。',5.95,.12)
ax.remove();fields=[];mesh=20
z=np.linspace(0,200,4*mesh+1);cap=45+60*(1-np.cos(np.pi*np.clip((z-40)/100,0,1)))/2
r=np.concatenate([np.tile(np.linspace(21,37,mesh+1),(len(z),1)),37+(cap[:,None]-37)*np.arange(1,mesh+1)/mesh],axis=1)
ids=np.arange(r.size).reshape(r.shape);a,b,c,d=ids[:-1,:-1],ids[:-1,1:],ids[1:,:-1],ids[1:,1:]
tri=np.concatenate([np.stack([a,b,d],axis=-1).reshape(-1,3),np.stack([a,d,c],axis=-1).reshape(-1,3)])
verts=np.c_[r.ravel(),np.repeat(z,r.shape[1])]
for i,v in enumerate(x['terminal']):
 peak,_,field,xy=fe.solve(mesh,v['sigma']/fe.CONDUCTIVITY['XLPE'])
 assert np.allclose(xy,verts[tri].mean(1))
 mask=(xy[:,0]>37)&(xy[:,1]>=40)&(xy[:,1]<=100)
 fields.extend(dict(material=v['name'],triangle=int(k),r_mm=xy[k,0],z_mm=xy[k,1],field_kV_mm=field[k]) for k in np.flatnonzero(mask))
 p=fig.add_axes([.085+i*.20,.19,.17,.55]);h=p.tripcolor(mtri.Triangulation(*verts.T,triangles=tri[mask]),facecolors=field[mask],cmap='viridis',vmin=0,vmax=12)
 p.set_aspect('equal');p.set_xlim(36,86);p.set_ylim(40,100);p.set_xticks([37,57,77]);p.set_title(v['name'].replace('EPDM-',''),fontsize=11);p.set_xlabel('r（mm）')
 if not i:p.set_ylabel('z（mm）')
 else:p.set_yticklabels([])
 p.text(.5,1.15,f'{peak:.3f} kV/mm',transform=p.transAxes,ha='center',fontsize=10)
fig.colorbar(h,cax=fig.add_axes([.9,.30,.017,.38])).set_label('场强（kV/mm）')
finish(fields,'research/terminal.py + taskF5/附件.json','本轮有限元计算','颜色是单元场强，图上方标注取样区最大值。四幅图的几何与色标相同，可对比场强集中的位置。','空白处未显示，场强并非零。图形为简化模型，非实物测量。')
s='taskF2/接头证据增补.csv';j=x['joint'];names=[v['name'] for v in j if v['temp']==30]
make('J01','中间接头配方的同温电热筛选','每个点代表一个配方在一个温度下的两项观测。虚线为演示门槛，浅色区同时满足两项。',5.9,.11);ax.remove()
for i,t in enumerate([30,50,70]):
 p=fig.add_axes([.09+i*.305,.23,.266,.51]);p.set_xlim(.135,.23);p.set_ylim(75,153)
 p.fill_between([.17,.23],100,153,color='#d9f3ea');p.axvline(.17,ls='--',lw=1,color=C[0]);p.axhline(100,ls='--',lw=1,color=C[0])
 items=[v for v in j if v['temp']==t]
 for k,v in enumerate(items):
    a,b=v['conductivity'],v['field'];p.scatter(a,b,s=32,color=C[0] if v['passed'] else C[1],zorder=4)
    dx,dy=4,5
    if (t,k) in [(30,6),(50,6),(70,6)]:dx,dy=6,3
    if (t,k) in [(30,5),(50,5),(70,5)]:dx,dy=-12,-1
    if (t,k)==(30,4):dx,dy=6,-3
    if (t,k)==(70,4):dx,dy=6,-7
    if (t,k)==(70,1):dx,dy=-11,4
    if (t,k)==(70,2):dx,dy=6,-2
    if (t,k)==(30,6):dx,dy=6,5
    if (t,k)==(30,5):dx,dy=-13,-3
    p.annotate(str(k+1),(a,b),xytext=(dx,dy),textcoords='offset points',fontsize=9)
 p.set_title(str(t)+' ℃     '+str(sum(v['passed'] for v in items))+' / 7',weight='bold',pad=12)
 p.set_xticks([.14,.17,.20,.23]);p.set_xlabel('导热率  W/(m·K)');p.set_yticks([80,100,120,140]);p.grid(axis='y',color='#d9e2e9')
 if not i:p.set_ylabel('直流特征击穿场强（kV/mm）')
 else:p.set_yticklabels([])
fig.text(.045,.095,'    '.join(str(i+1)+' '+n for i,n in enumerate(names)),fontsize=9.2)
finish(j,s,'公开原文图值转录','门槛取 100 kV/mm 和 0.170 W/(m·K)。50 ℃ 仅均质 20% 同时满足，70 ℃ 表中无满足组合。','七个方案共用基材，图中门槛是筛选示例，并非工程合格线。')
for key,m,title,ylab in [('J02','field','各接头配方的特征击穿场强','特征击穿场强（kV/mm）'),('J03','conductivity','各接头配方的导热率','导热率  W/(m·K)')]:
 bar(key,title,'按同一配方分组，保留三个试验温度下的图中标注值。',names,{str(t)+' ℃':[u[m] for u in j if u['temp']==t] for t in [30,50,70]},ylab,s,'公开原文图值转录','七个配方的标注场强均随试验温度升高而降低。' if m=='field' else '均质 30% 的三个温度标注值均为同温最高，但不能据此认定其击穿性能最优。','取自 Zhang 等论文图 8–10，未生成缺失点或误差条。',2 if m=='field' else 3)
r=read('执行核对.json');groups=[[x for x in r if x['id'][0]==k and not x['ask']] for k in ['F','H','J']]
bar('V01','条件确认功能的浏览器回放','仅统计原来有明确数值答案的 48 题。脚本分别执行默认草稿和采用已存模型草稿。',['F2　12 题','F3　16 题','F4　20 题'],{'默认一致确认':[sum(x['agreed'] for x in a) for a in groups],'采用模型草稿':[sum(x['strict'] for x in a) for a in groups]},'语义与候选集合均正确（题）','taskF5/浏览器回归.json + taskF4/逐题.json','本轮浏览器回放','一致确认 27/48，脚本采用模型草稿后 47/48。F04 的“矿缆”用途仍需追问。','脚本已知操作路径，未测人工编辑成功率，也未重新调用 GPT。',cap=20)
a=read('本机评分.json')
bar('V02','本机解析与筛选的端到端回归','复用 E 阶段 12 张条件卡的两种问法。自动采用本地草稿、确认并核对结果。',['标准表述','改写表述'],{name:[sum(v[k] for v in a if v['style']==j) for j in range(2)] for name,k in [('条件语义一致','semantic'),('集合一致','correct')]},'通过题数（每组 12 句）','taskF5/本机回归.json + taskE/分组需求与参考答案.json','本轮本机服务实测','两组的语义和候选集合均通过。这项测试验证已有需求进入新版界面后的兼容性。','改写句共享参考卡，不是 24 个独立工程需求。')
pdf.close();write('图表索引.json',catalog)
html=['<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>EPDM 研究图集</title><style>body{margin:auto;max-width:1030px;background:#edf3f4;color:#173446;font:16px/1.7 "Microsoft YaHei",sans-serif;padding:20px}img{width:100%}article{padding:18px;background:white;margin:18px 0;border-radius:10px}a{color:#00675d;margin-right:14px}small{overflow-wrap:anywhere}nav{display:flex;flex-wrap:wrap;gap:9px}h2{font-size:19px}</style><h1>EPDM 材料选型研究图集</h1><p>2026.12.15　|　Python 重绘　|　论文与答辩用图</p><nav>']
for v in catalog:html.append('<a href="#'+v['id']+'">'+v['id']+'</a>')
html.append('</nav>')
guide=['# 图注、意义与解释','以下依次给出每幅图的统计口径、主要观察和结论边界。每图配有可核对的同名 CSV。']
for v in catalog:
 k=v['id'];links=''.join(f'<a href="figures/{k}.{ext}">{ext.upper()}</a>' for ext in ['png','svg','pdf','csv'])
 html.append(f'<article id="{k}"><img loading="lazy" src="figures/{k}.png" alt="{v["title"]}"><p>{v["meaning"]}</p><small>数据来源　{v["source"]}</small><br>{links}<a href="#">回顶部</a></article>')
 guide.extend([f'## [{k}　{v["title"]}](figures/{k}.png)',v['subtitle'],v['meaning'],v['limit'],f'依据　{v["source"]}　[绘图数据](figures/{k}.csv)'])
(P/'图注与解释.md').write_text('\n\n'.join(guide),encoding='utf8')
(P/'研究图集.html').write_text(''.join(html)+'</html>',encoding='utf8')
print('Figures',len(catalog))


