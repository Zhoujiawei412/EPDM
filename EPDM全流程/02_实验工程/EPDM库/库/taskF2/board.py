from pathlib import Path
import json
P=Path(__file__).resolve().parent
html="""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>F2 · EPDM 证据实验</title><style>
*{box-sizing:border-box}body{background:#f1f4f5;color:#15334a;margin:auto;max-width:1140px;padding:24px;font:15px/1.6 "Microsoft YaHei",sans-serif;font-variant-numeric:tabular-nums}section,article{background:white;border-radius:13px;padding:19px 24px;margin-top:16px}header,.row{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}h1,h2,p{margin:0}h1{font-size:28px}h2{font-size:19px}small,p{font-size:14px;color:#51687b}b,a{color:#007569}select{padding:6px;border:1px solid #c8d6df;background:white;border-radius:6px;color:#163853;font-size:14px}table{width:100%;border-spacing:0;text-align:right;margin:10px 0}td,th{padding:6px;border-bottom:1px solid #edf1f4}th{color:#526880;font-weight:400;font-size:14px}td:first-child,th:first-child{text-align:left}.bar{background:#e8eff2;display:inline-block;width:63%;margin-right:8px;text-align:left;border-radius:2px;overflow:hidden}i,.bar{height:11px}i{display:block;background:#27739a}.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}summary{cursor:pointer}#note{background:#eaf7f4;padding:9px 14px;border-radius:6px;color:#075e58}#detail{padding:8px 0;color:#275575}footer{padding:15px 0}a{margin-right:15px}@media(max-width:850px){.pair{display:block}.bar{display:none}body{padding:9px;font-size:13px}section,article{padding:12px}td,th{padding:3px;font-size:12px}h1{font-size:22px}h2{font-size:17px}select{max-width:100%}table{overflow-wrap:anywhere}}
</style><header><div><b>EPDM　/　F2　　2026.12.15</b><h1>需求能否读准，缺证时先核哪份资料？</h1></div><small>7 个来源　·　21 个问题　·　每组 200 次配对模拟</small></header>
<section><div class=row><h2>01　有限预算下的证据恢复</h2><div>缺失 <select id=m><option>30%</option><option selected>50%</option><option>70%</option><option>整簇</option></select>　成本 <select id=c><option value=簇>按文献</option><option value=页>按目标页</option><option>Z不可得</option></select>　预算 <select id=b></select></div></div>
<table><thead><tr><th>复核策略</th><th style="width:30%">可行召回</th><th>来源等权</th><th>首位确认</th><th>问题覆盖</th><th>失败 / 尝试</th></tr></thead><tbody id=results></tbody></table>
<p id=note></p><p>召回按 60 个满足条件的问题与候选组合计算。来源等权为 7 份资料召回率的均值。16 个问题有唯一首位。整簇模式同时隐藏全部来源。</p></section>
<div class=pair><article><h2>02　新增 24 道中文需求题</h2><table><thead><tr><th>方法</th><th>条件全对</th><th>集合一致</th><th>应追问却出候选</th></tr></thead><tbody id=lang></tbody></table>
<p>每列各 12 题。集合一致要求编译成功。GPT 两组均追问 12/12，另有一道“矿缆”题与预设分歧。词表仅命中 2 题。</p><br><div class=row><b>逐题回看</b><select id=q></select></div><div id=detail></div><p>同模型分组隔离，组内共享上下文。预设答案未经人类专家独立复核。</p></article>
<article><div class=row><h2>03　接头配方的同温比较</h2><select id=t><option value=0>30 ℃</option><option value=1 selected>50 ℃</option><option value=2>70 ℃</option></select></div>
<table><thead><tr><th>方案</th><th>场强 kV/mm</th><th>导热率 W/(m·K)</th><th>同时达标</th></tr></thead><tbody id=thermal></tbody></table><p id=pass></p><p>演示门槛取特征击穿场强 ≥ 100 kV/mm、导热率 ≥ 0.170 W/(m·K)。数据来自 <a href="https://doi.org/10.1049/hve2.12502">Zhang 等图 8–10</a>，仅作论文内比较。</p></article></div>
<footer><a href="README.md">审阅报告</a><a href="策略审阅.csv">全量策略</a><a href="接头证据增补.csv">原图转录</a><a href="复核台账.json">待核清单</a></footer><script>
const [d,den,L,Q,T]=DATA, el=id=>document.getElementById(id),val=id=>el(id).value,pc=x=>(100*x).toFixed(1)+'%',tr=a=>'<tr>'+a.map(x=>'<td>'+x+'</td>').join('')+'</tr>'
function budget(){let v=val('b')||2;el('b').innerHTML=Array.from({length:val('c')=='页'?11:8},(_,i)=>'<option>'+i+'</option>').join('');el('b').value=Math.min(v,el('b').length-1);draw()}
function draw(){let rows=d.rows.filter(x=>x.mode==val('m')&&x.cost==val('c')&&x.budget==val('b')),avg=x=>x.bydoc.reduce((s,n,i)=>s+n/den[i],0)/1400
el('results').innerHTML=rows.map((x,i)=>tr([x.policy,'<span class=bar><i style="width:'+pc(x.hit/x.den)+';background:'+(i==2?'#008270':'#37769f')+'"></i></span>'+pc(x.hit/x.den),pc(avg(x)),pc(x.cert/x.possible),pc(x.coverage/x.queries),(x.attempt-x.success)+' / '+x.attempt])).join('')
let [r,,s]=rows;el('note').innerText='最多补项相对随机　｜　可行召回差 '+((s.hit-r.hit)*100/s.den).toFixed(2)+' 个百分点　·　来源等权差 '+((avg(s)-avg(r))*100).toFixed(2)+' 个百分点　·　首位确认差 '+((s.cert-r.cert)*100/s.possible).toFixed(2)+' 个百分点'}
function temp(){let n=0,j=val('t');el('thermal').innerHTML=T.map(([s,e,l])=>{let ok=e[j]>=100&&l[j]>=.17;n+=ok;return tr([s,e[j],l[j].toFixed(3),ok?'<b>是</b>':'否'])}).join('');el('pass').innerHTML='<b>同时满足 '+n+' / 7</b>'}
el('lang').innerHTML=L.new.slice(0,4).map(x=>tr([x.method,x.numeric,x.sets,x.outputsOnAsk])).join('')
el('q').innerHTML=Q.map(x=>'<option>'+x.id+'</option>').join('')
function query(){let x=Q[el('q').selectedIndex];el('detail').innerText=x.text+'\u005cn预设 '+x.expected+'　直接 GPT '+x.answers[0]+'\u005cn词表 GPT '+x.answers[1]+'　D2 '+(x.errors[1]?'编译拦截':'返回 '+x.sets[1].length+' 个候选')+(x.id=='F12'?'。两组 GPT 均解析正确，但原句中的「或以下」触发编译拦截。':'')}
el('q').value='F09';el('q').onchange=query;el('m').onchange=el('b').onchange=draw;el('c').onchange=budget;el('t').onchange=temp;budget();query();temp()
</script></html>"""
def g(n):return json.loads((P/(n+'.json')).read_text(encoding='utf8'))
(P/'F2研究看板.html').write_text(html.replace('DATA',json.dumps([g('文献实验'),g('验收')['sourceFeasible'],g('模型核验'),g('新题逐项'),g('附件数据')],ensure_ascii=False)),encoding='utf8')

