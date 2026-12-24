from make import *
import html
summary=load(P/'语言汇总.json');results=load(P/'补证汇总.json')
audit=load(P/'验收.json')
rows=load(P/'解析逐句.json')
labels=list(results['all']['50%'])
colors=['#607c91','#b66639','#007967','#4453a0','#985186']
def bar(label,x,c,t):
 return f'<div class="bar"><span>{label}</span><div class="track"><i style="width:{100*x:.3f}%;background:{c}"></i></div><strong>{t}</strong></div>'
def table(a):
 return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<td>'+html.escape(str(t))+'</td>' for t in row)+'</tr>' for row in a)+'</table></div>'
def lang(style):
 return ''.join(bar(v['method'],v['exact']/12,colors[i],str(v['exact'])+'/12') for i,v in enumerate([x for x in summary['summary'] if x['style']==style]))
def summarybars():
 return ''.join(bar(k,results['all']['50%'][k][1]['recall'],colors[i],f"{results['all']['50%'][k][1]['recall']:.1%}") for i,k in enumerate(labels))
def changes():
 a=[['研究场景','可行项次','随机命中','少缺项优先命中','召回差值']]
 for s,z in results['scenes'].items():
    x,y=[z['50%'][m][1] for m in ('随机','少缺项优先')]
    a.append([scene[s],x['need'],x['hit'],y['hit'],f"{100*(y['recall']-x['recall']):+.2f} 个百分点"])
 return table(a)
def itemtable():
 return table([['问题','场景','随机','上界优先','少缺项优先','仅少缺项','仅下界']]+[[r['code'],scene[r['scene']],*r['hits']] for r in results['paired']])
def detail():
 return table([['语体','方法','条件全对','集合全对','漏选项次','集合外项次']]+[[r['style'],r['method'],r['exact'],r['sets'],r['miss'],r['false']] for r in summary['summary']])
def analytic():
 z=load(P/'单步精确期望.json')
 return table([['独立缺失率','不查','随机查','仅少缺项','理论增益']]+[[f'{float(k):.0%}',*[f'{r["total"][t]:.2%}' for t in ('base','random','fewest')],f'{100*(r["total"]["fewest"]-r["total"]["random"]):.2f} 个百分点'] for k,r in z.items()])
doc="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>F1 · 模型贡献与证据补强</title>
<style>*{box-sizing:border-box}body{margin:22px auto;padding:0 3%;max-width:1220px;background:#edf3f4;color:#173849;font:15px/1.7 Microsoft YaHei,sans-serif}header,section,article{padding:20px 25px;border-radius:15px;background:white;margin-bottom:14px;min-width:0}header{background:#10364a;color:white;border-top:5px solid #17a18c}header small{letter-spacing:2px;color:#93e2ce}h1,h2,p{margin:5px 0 10px}h1{font-size:27px}h2{font-size:19px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}.bar{display:grid;grid-template-columns:7em 1fr 4.6em;align-items:center;gap:9px;margin:9px 0}.track{background:#e7edef;border-radius:4px}.track i{display:block;height:15px;border-radius:4px}b,a,summary{color:#007568}summary{cursor:pointer}details{margin:9px 0}.scroll{overflow:auto;max-height:350px}table{border-collapse:collapse;white-space:nowrap;width:100%}td{padding:7px;border-bottom:1px solid #e3eaed;font-size:14px}tr:first-child td{background:#e8f2ef;position:sticky;top:0;font-weight:600}label{margin:5px 18px 5px 0;display:inline-block}select{padding:7px;border:1px solid #adc5cb;border-radius:7px;font:inherit;color:inherit}.note{background:#fff3df;color:#8a4217;padding:10px;border-radius:7px}strong{text-align:right}.score{font-size:23px;color:#0b7069;margin:5px 0}.sub{color:#557080;font-size:14px}@media(max-width:760px){.grid{display:block}body{font-size:14px}header,section,article{padding:15px}h1{font-size:21px}.bar{grid-template-columns:6em 1fr 4em}}</style>
<header><small>EPDM　/　F1　 ·　2026.12.15</small><h1>GPT 帮助读懂换句式的需求，证据仍决定能否推荐</h1>会话内试验　·　36 句人工需求　·　64 行匿名候选　·　3 个来源的 16 个样品　·　未调用远程 API</header>
<div class="grid"><article><h2>01　换句式后，能否完整提取条件</h2><p class="sub">12 条迁移题　·　场景、硬门槛、方向、数值和单位</p>"""+lang('迁移')+"""
<p>标准题三种方法均为 12/12。第一批口语题中，配套词表与 GPT 同为 12/12。换句式后才出现差异。</p>
<div class="note">同一会话参与出题与作答。这里测量一次辅助解析的表现，不能外推真实 API 准确率。</div></article>
<article><h2>02　每题只补查一项，能找回多少可行项</h2><p class="sub">50% 随机缺失　·　每种策略实际复核 2,275 次</p>"""+summarybars()+"""
<p>前三行是预设比较。后两行是事后消融。<b>仅少缺项</b>表示同样缺项数时随机打破并列。</p></article></div>
<section><h2>03　同样的核查预算，结果随缺失方式变化</h2>
<label>场景 <select id="scene"><option value="all">全部研究</option><option value="M">采煤机</option><option value="P">潜油泵</option><option value="C">充电电缆</option></select></label>
<label>遮蔽 <select id="mode">"""+''.join('<option>'+k+'</option>' for k in results['all'])+"""</select></label>
<label>每题复核上限 <select id="budget"><option>0</option><option>1</option><option>2</option><option>3</option></select></label>
<div id="gain" class="score"></div><div id="dynamic"></div><p id="risk" class="sub"></p>
<p class="sub">每组 200 次配对遮蔽。可行项次按各题可行材料数累加，重复遮蔽没有增加独立样品。整来源模式中，预算大于零表示假设仍可单项回查，无法取得原文时请选 0。</p></section>
<section><h2>04　拆到不同研究，增益并不一致</h2>"""+changes()+"""
<p>固定 50% 随机遮蔽，预算 1。少缺项优先先看缺失硬条件数，再看效用下界。12 组中 7 组增加、3 组下降、2 组持平。首位可确认次数为 86，随机策略为 88。</p><details><summary>逐题查看命中项次</summary>"""+itemtable()+"""</details></section>
<section><h2>05　只允许查一个单元，哪些候选有机会立即确认？</h2><p>若有两项及以上硬条件未知，补一项仍不够。把机会留给仅差一项且无已知违例的候选，可以提高或保持当轮预期确认数。此处两组均随机打破并列。</p>"""+analytic()+"""<p class="sub">事后解析核算，固定 12 张卡，按独立缺失概率积分。表中是理论期望，上方是有限次模拟。若一次取回整篇文献、单元成本不同或要确认首位，不适用该保证。</p></section>
<section><h2>06　语言理解与材料判断分开核验</h2>"""+detail()+"""
<p>在相同可见数据上，匿名题共 7 行满足、42 行违反、15 行缺证。GPT 和 C2 均判断正确 64/64，未观察到模型在查表环节的额外增益。集合外项包括错误场景或查值误收，不能全部解释为材料性能违规。</p>
<label>核对问句 <select id="example" style="max-width:100%"></select></label><div id="sentence"></div>
<details><summary>本轮审核与限制</summary>
<p>通过 """+str(len(audit))+""" 项程序检查。词表与第一批模板配套。迁移题仍由同一方编写，GPT 只取一次答案，无模型版本、计费及多次复现。仅针对可核对的文献内数据，直流附件未参与定量外推。</p></details>
<p><a href="解析逐句.json">逐句数据</a>　·　<a href="补证汇总.json">补证明细</a>　·　<a href="匿名逐表.json">匿名判断</a></p></section>
<script>
const $=id=>document.getElementById(id),r="""+json.dumps(results,ensure_ascii=False)+""",lang="""+json.dumps(rows,ensure_ascii=False).replace('</','<\\/')+""";
const fmt=x=>(100*x).toFixed(2)+'%';
function render(){
 let s=$('scene').value,d=(s==='all'?r.all:r.scenes[s])[$('mode').value],b=+$('budget').value,a=d['少缺项优先'][b],z=d['随机'][b];
 $('gain').textContent='少缺项优先相对随机复核　'+(a.hit-z.hit>=0?'+':'')+(a.hit-z.hit)+' 项次　/　'+(100*(a.recall-z.recall)).toFixed(2)+' 个百分点';
 $('dynamic').innerHTML='<div class="scroll"><table><tr><td>策略</td><td>命中 / 可行</td><td>召回率</td><td>核查单元</td><td>有输出的问题</td><td>可确认唯一首位</td></tr>'+Object.entries(d).map(([m,v])=>{let t=v[b];return '<tr><td>'+m+'</td><td>'+t.hit+' / '+t.need+'</td><td>'+fmt(t.recall)+'</td><td>'+t.cost+'</td><td>'+t.covered+' / '+t.queries+'</td><td>'+t.cert+'</td></tr>'}).join('')+'</table></div>';
 $('risk').textContent='若按少缺项优先复核后把尚未排除者全部放行，将有 '+a.unproved+' 项次仍缺硬证据。用遮蔽前真值核对，其中 '+a.bad+' 项次有明确违例。严格策略违例为 '+(a.hit?'0 / '+a.hit:'NA（没有输出）')+'。'
}
$('mode').value='50%';$('budget').value='1';for(let id of ['scene','mode','budget'])$(id).onchange=render;render();
for(let i=0;i<lang.length;i+=3)$('example').add(new Option(lang[i].style+' '+(i/3+1),i));
function question(){
 let i=+$('example').value,n=$('sentence');n.replaceChildren();
 for(let t of lang.slice(i,i+3)){let p=document.createElement('p');p.textContent=(t===lang[i]?t.text+'　':'')+t.model+'　'+(t.card.scene||'场景缺失')+'　'+t.card.rules.map(a=>[a.metric,a.op,a.value,a.upper,a.unit].join(' ')).join(' / ')+'　'+(t.exact?'条件一致':'条件不同');n.append(p)}
}
$('example').onchange=question;$('example').value='24';question();
</script></html>"""
(P/'F1研究看板.html').write_text(doc,encoding='utf8')
