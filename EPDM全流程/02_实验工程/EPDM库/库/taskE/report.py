from reference import *
import sys,math
from html import escape
sys.path.insert(0,str(B))
from query import rank
metrics=load(P/'评价汇总.json')
perf=load(P/'性能.json')
fix=load(P/'修复回归.json')
checks=load(D/'D2验收.json')
assert checks['html']==sha(D/'D2离线选型.html') and d['engine']==sha(D/'engine.js')
details=load(P/'逐题审阅.json')
def percent(x):return 'NA' if x is None else f'{100*x:.1f}%'
def tbl(rows):
 return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<td>'+escape(str(t))+'</td>' for t in row)+'</tr>' for row in rows)+'</table></div>'
def graph(key,title):
 s='<svg viewBox="0 0 450 224" role="img" aria-label="'+title+'"><g font-size="12" fill="#426173">'
 for t in range(0,101,25):
    y=182-1.55*t
    s+=f'<path d="M48 {y}H432" stroke="#dce6e9"/><text x="4" y="{y+4}">{t}%</text>'
 if key=='risk':
    s+='<path d="M48 174.25H432" stroke="#a95133" stroke-dasharray="5 4"/><text x="304" y="169" fill="#9f3d29">观察上限 5%</text>'
 for k in range(1,10):s+=f'<text x="{48+(k-1)*47}" y="204" text-anchor="middle">{k}</text>'
 for method,color in [('仅理想点','#c47716'),('仅加权','#4957a0'),('硬筛加权','#008275')]:
    line=[]
    for i,v in enumerate(metrics['curves'][method]):
        x=48+i*47;y=182-155*v[key]
        line.append(f'{x},{y}')
        s+=f'<circle cx="{x}" cy="{y}" r="3.7" fill="{color}"><title>{method} K={i+1} · {percent(v[key])}</title></circle>'
    s+=f'<polyline points="{" ".join(line)}" stroke="{color}" stroke-width="2.5" fill="none"/>'
 return '<article><h2>'+title+'</h2>'+s+'<text x="201" y="222">返回上限 K</text></g></svg></article>'
def ranking(part,k):
 rows=[['方法','正确 / 返回','违例 / 可核','召回','覆盖','精确率','固定槽命中','首相关均位']]
 for label,v in metrics[part].items():
    a=v[k-1]
    rows.append([label,str(a['hit'])+' / '+str(a['n']),f"{a['bad']} / {a['bad']+a['hit']}",percent(a['recall']),percent(a['coverage']),percent(a['precision']),percent(a['slots']),round(a['firstMean'],2) if a['firstMean'] else 'NA'])
 return tbl(rows)
def latency(name,x):return [name,x['n'],round(x['median'],2),round(x['P95'],2),round(x['qps'],1)]
qset=load(B/'新增问题.json')
ret=[]
for mode in ['关键词','语义','混合','扩展混合']:
 pred=[next((t['id'] for t in rank(q,mode)),None) for q,_ in qset]
 ret.append([mode,sum(t==k for t,(_,k) in zip(pred,qset) if k is not None),sum(t!=None for t,(_,k) in zip(pred,qset) if k is None)])
save('摘要消融.json',ret)
cases=load(P/'执行.json')['all']
stability=[[s['code'],y[0],y[1],percent(y[2])] for s in cases if s['code'].startswith('T') for y in s['sensitivity']]
rows=[['场景','问句','集合正确','召回','违例 / 可核','漏项','待核输出','无解识别','错引 / 已引']]
for k,v in metrics['end'].items():
 rows.append([sc.get(k,k),v['questions'],v['exactSet'],f"{v['hit']}/{v['need']}",f"{v['bad']}/{v['n']}",v['miss'],v['unknown'],str(v['reject'])+'/'+str(v['empty']) if v['empty'] else 'NA',f"{v['wrongCite']}/{v['cites']}"])
masks=[['遮蔽范围','策略','命中 / 23','明确违例','无据仍推','覆盖率']]
for k,z in metrics['mask'].items():
 for j,t in z.items():masks.append([k,'缺证暂缓' if j=='strict' else '忽略未知',t['hit'],t['bad'],t['unsupported'],percent(t['coverage'])])
a=metrics['parse']['测试']
assert (a['exact'],a['n'],len(fix['rows']))==(23,24,24)
assert all(metrics['curves']['硬筛加权'][k]==metrics['curves']['B3 联查'][k] for k in range(9))
html=f"""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>任务 E1 · 选型系统实验审阅</title>
<style>*{{box-sizing:border-box}}body{{font:15px/1.65 Microsoft YaHei,sans-serif;color:#19394b;background:#edf2f3;max-width:1220px;padding:0 3%;margin:24px auto}}header,article,section{{padding:20px 24px;margin-bottom:14px;border-radius:14px;background:white;min-width:0}}header{{background:#10374b;color:white;border-top:5px solid #0a9280}}header small{{color:#94e5cc;letter-spacing:2px}}h1,h2,p{{margin:5px 0 10px}}h1{{font-size:28px}}h2{{font-size:19px}}.grid,.tiles{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.tiles{{grid-template-columns:repeat(4,1fr)}}.tiles article{{padding:15px 20px}}b,a,summary{{color:#007568}}.tiles b{{font:700 30px/1.4 Arial;display:block}}.legend{{text-align:center;margin:6px 0 12px}}.scroll{{overflow:auto;max-height:420px}}table{{width:100%;border-collapse:collapse;white-space:nowrap;font-size:14px}}td{{text-align:left;padding:8px;border-bottom:1px solid #dce7e8}}tr:first-child td{{position:sticky;top:0;background:#e3f1ef;font-weight:600}}details{{margin:12px 0}}summary{{cursor:pointer}}svg{{width:100%;display:block}}.warn{{background:#fff3df;color:#834319;padding:12px}}@media(max-width:700px){{.grid{{display:block}}.tiles{{grid-template-columns:1fr 1fr}}h1{{font-size:22px}}article,header,section{{padding:14px}}.tiles b{{font-size:24px}}}}</style>
<header><small>EPDM　/　D2 + E1　 ·　2026.12.14</small><h1>硬约束筛选减少了违例，排序方法未提高召回</h1>内部回顾性评价　·　3 个研究场景　·　16 个配方样品　·　12 组定量测试，另有 3 组校准与 9 组边界挑战</header>
<div class="tiles"><article>首测硬条件完全正确<b>23 / 24</b>按问句计</article><article>端到端可行项召回<b>44 / 46</b>不限返回数</article><article>硬筛加权前三召回<b>21 / 23</b>按标准卡计</article><article>双端软件检查<b>{len(checks['checks'])} / {len(checks['checks'])}</b>含回放与异常恢复</article></div>
<div class="legend"><b>● 硬筛加权、B3 联查、硬筛理想点重合</b>　<span style="color:#4957a0">● 仅加权</span>　<span style="color:#ad620d">● 仅理想点</span></div>
<div class="grid">{graph('recall','01　有据可行牌号召回率')}{graph('risk','02　已核输出的违例比例')}</div>
<section><h2>03　正确需求卡下的排序对照</h2>
<p>每组只取一张标准卡。硬筛后前三命中 21 项，K≥5 覆盖全部 23 项。B3 原顺序也达到同样结果。两种仅评分方法会返回违反门槛的样品。</p>
<label>返回上限 K　<select id="choose">{''.join(f'<option value="{k}">{k}</option>' for k in range(1,10))}</select></label>
{''.join(f'<div class="rank" data-k="{k}" '+('' if k==3 else 'hidden')+'>'+ranking('curves',k)+'</div>' for k in range(1,10))}
<p>精确率按实际返回量计算。固定槽命中为正确数除以题数与 K 的乘积。首相关均位仅统计命中题。仅评分法将排序前 K 项视为拟推荐，供反事实对照。</p>
<details><summary>相同覆盖的配对子集 · 固定 K=3</summary>{ranking('paired',3)}只保留 10 组真值非空问题，五种方法均有输出。该子集排除了两组无解问题，存在选择偏差。</details>
<details><summary>500 次权重扰动下的稳定性</summary>{tbl([['问题','牌号','名次','前三席位频率']]+stability)}组规模不超过 3 时前三频率恒为 100%。没有独立分级标签，未计算 nDCG。</details></section>
<section><h2>04　从中文到证据的首次测试</h2>
{tbl(rows)}
<p>36 个硬条件中漏提 1 个，方向正确 35/36，数值及单位正确 35/36。字段微 F1 为 {a['F1']:.3f}，含场景与牌号字段，空牌号也计一个字段。澄清判断 23/24。另有 18 条挑战表达通过既定行为检查。</p>
<p class="warn">失败例 T11 的“充电缆介损不能超过5.8e-4”未提取出指标，漏掉两个可行项。修复后在原 24 句上复跑，集合全部一致。此成绩只作回归记录。</p>
<details><summary>展开 48 条输入与判据</summary>{tbl([['分组','编号','问句','硬条件','行为或集合','拦截原因']]+[[x['split'],x['code'],x['text'],'一致' if x['hard'] else '不同','通过' if x.get('challenge',x.get('exactSet')) else '失败',x['stop'] or ''] for x in details])}</details></section>
<section><h2>05　遮蔽证据后，系统付出了多少召回代价</h2>{tbl(masks)}<p>保留遮蔽前真值核算全部候选，不限 K。忽略未知时，“无据仍推”和“明确违例”可能重叠。来源被全部遮蔽后严格策略无输出，风险为 NA。</p>
<details><summary>检索词表消融 · 已见开发题</summary>{tbl([['摘要方式','首位正确 / 20','范围外仍命中 / 8']]+ret)}
中英文规则已见过部分题目。这里仅检查摘要定位，无法据此评价 GPT 或数值筛选的因果收益。</details></section>
<section><h2>06　软件性能与边界</h2>
{tbl([['环节','串行次数','中位 ms','P95 ms','次/秒'] ,latency('Node 结构化编译与推荐',perf['nodeWarm']),latency('本机 HTTP 规则解析',perf['httpWarm']),latency('修复后 Edge 解析至更新 DOM',dict(n=24,P95=fix['p95'],**fix))])}
<p>{escape(perf['cpu'])}，{perf['node']}，Edge {fix['edge']}。Node 进程峰值约 {perf['peakKiB']/1024:.1f} MiB，管理服务启动 {perf['serverStart']:.1f} ms，首次 HTTP 解析 {perf['httpFirst']:.1f} ms。各环节输入与计时边界不同，不可直接相减。无真实 GPT 调用，服务费用与远程性能待测。</p>
<p>这批题来自已知材料和独立计算规则。小样本中零违例不能证明真实工程风险低于 5%。直流附件缺跨牌号同工况真值，未纳入上面的定量排序。</p>
<a href="../taskD/D2离线选型.html">打开 D2 离线系统</a>　·　<a href="评价汇总.json">原始汇总</a>　·　<a href="逐题审阅.json">逐题检查</a></section>
<script>const s=document.querySelector('#choose');s.value='3';s.onchange=()=>document.querySelectorAll('.rank').forEach(x=>x.hidden=x.dataset.k!==s.value)</script></html>"""
(P/'E1可视化审阅.html').write_text(html,encoding='utf8')
files=[P/f for f in ['protocol.md','reference.py','run.py','baseline.py','bench.cjs','score.py','integration.cjs','report.py','分组需求与参考答案.json','独立证据表.json','输入.json','执行.json','评价汇总.json','性能.json','修复回归.json','逐题审阅.json','E1可视化审阅.html']]+[D/f for f in ['engine.js','compiler.cjs','D2快照.json','D2离线选型.html','parser.py']]+[B/'engine.py',B/'query.py',B/'service.py',B.parent/'evidenceA/batch2/materials.sqlite']
save('文件指纹.json',{str(x.relative_to(P.parent)):sha(x) for x in files})

