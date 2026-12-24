from pathlib import Path
from html import escape
import json,hashlib
P=Path(__file__).resolve().parent
def read(name):return json.loads((P/name).read_text(encoding="utf8"))
r=read("D1验收.json")
d=read("snapshot.json")
assert r['snapshot']==d['hash'] and r['html']==hashlib.sha256((P/'D1离线选型.html').read_bytes()).hexdigest()
def bars(values,colors):
 return '<div class="bar">'+''.join(f'<i style="width:{100*n/sum(values)}%;background:{color}"></i>' for n,color in zip(values,colors))+'</div>'
def row(v):
 a,b,c=v['states']
 return f"""<tr><td>{escape(v['name'])}</td><td>{bars([a,b,c],['#007d70','#d89b32','#bc5543'])}</td><td>{a}</td><td>{b}</td><td>{c}</td><td>{v['ranked']}</td></tr>"""
x=d['crosswalk']
old=[t for t in d['catalog'] if t[2] and t[2]!='EPM' and '充油' not in t[2] and t[3]=='ENB' and t[4] in (0,None)]
pending=[(g,v) for g,v in x.items() if v!='明确零充油']
assert len(old)==176 and len(x)==22 and len(pending)==8
html=f"""<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>C2 / D1 双端审阅</title>
<style>*{{box-sizing:border-box}}body{{background:#eff4f4;color:#183649;font:15px/1.65 Microsoft YaHei,sans-serif;margin:24px auto;max-width:1120px;padding:0 3%}}header,article{{padding:21px 24px;background:white;border-radius:13px;margin-bottom:16px}}header{{background:#0f374b;color:white}}header span{{color:#88e6d1;letter-spacing:2px}}h1,h2,p{{margin:4px 0 10px}}h1{{font-size:28px}}h2{{font-size:19px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.bar{{display:flex;background:#dee8e9;height:15px;overflow:hidden;border-radius:5px;margin:7px 0}}.bar i{{display:block}}.scroll{{overflow:auto}}table{{width:100%;border-collapse:collapse;white-space:nowrap}}td,th{{padding:6px;border-bottom:1px solid #e2e9ee;text-align:left}}td:nth-child(2){{width:36%;min-width:130px}}summary,b,a{{color:#007667}}summary{{cursor:pointer}}small{{color:#536b80}}code{{overflow-wrap:anywhere}}@media(max-width:700px){{.grid{{display:block}}h1{{font-size:22px}}article,header{{padding:16px}}}}</style>
<header><span>EPDM　 /　C2 + D1　 ·　2026.12.14</span>
<h1>16 个案例的双端输出全部一致</h1>本机 HTTP 服务与断网 HTML 共用同一选型引擎。{len(r['checks'])} 项检查通过，验证的是计算一致性与软件行为，尚未测得独立推荐准确率。</header>
<div class="grid"><article><h2>01　主表与 A2 为什么相差 8 项</h2>主表 243 条中，176 条通过宽松筛选。
{bars([22,154],['#007d70','#db9c38'])}
<b>22 条明确为零</b>　·　154 条没有披露
{bars([14,5,3],['#007d70','#db9c38','#8d9eaf'])}
<b>14 条同键有据</b>　·　5 条暂缓　·　3 条待核别名
<details><summary>逐个核对 8 个未进入 A2 的牌号键</summary>{''.join('<p>'+escape(g)+'<br>'+escape(v)+'</p>' for g,v in pending)}</details></article>
<article><h2>02　并列时，前三席位如何分配</h2>门尼上限 45 MU，优先非充油。8 个同组样品完全同分，500 次扰动都维持并列。
<p>旧版按键值顺序分配席位</p>
{bars([1,1,1,5],['#366996']*3+['#e3ebef'])}
<p>新版每项折算 <b>3 ÷ 8 = 37.5%</b></p>
<div style="display:flex;gap:4px">{''.join('<div style="flex:1">'+bars([3,5],['#007d70','#e3ebef'])+'</div>' for _ in range(8))}</div>
<small>折算值总和等于 3，不能用于推断材料达标概率。</small></article></div>
<article><h2>03　每个案例中，有多少样品可以继续比较</h2>
<p><b>■ 逐项有据</b>　<span style="color:#9b660c">■ 科研待核</span>　<span style="color:#ae4435">■ 排除</span>　·　每行独立归一，数量按样品键统计。</p>
<div class="scroll"><table><tr><th>确认卡</th><th>状态分布</th><th>有据</th><th>待核</th><th>排除</th><th>可排</th></tr>{''.join(row(s) for s in r['stats'])}</table></div>
<small>“可排”是独立统计。仅偏好允许同组科研排序。只有一个合格样品、目标缺项或未设效用时不定名次。同牌号的不同来源可分别占一行。</small></article>
<article><h2>04　审阅结论与验证边界</h2><p>终端原胶条件中 8 条同时满足非充油和门尼门槛，但缺场景实测。矿缆两项门槛下只有 2032PM 逐项有据。两者都不作整机合格结论。</p>
<p>中文解析测试清除了模型密钥，验证本地回退。在线 GPT 服务质量、费用、跨来源外推及五维排序仍待验证。主表更新不会自动改写本次冻结证据。</p>
<details><summary>展开全部验收项与版本</summary><ol>{''.join('<li>'+escape(v)+'</li>' for v in r['checks'])}</ol>Edge {r['browser']}<br>快照 <code>{d['hash']}</code><br>引擎 <code>{d['engine']}</code></details>
<a href="D1离线选型.html">打开离线系统</a>　·　<a href="D1验收.json">查看机器验收记录</a></article></html>"""
(P/'双端审阅.html').write_text(html,encoding='utf8')
