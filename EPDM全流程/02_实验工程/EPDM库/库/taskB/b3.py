"""运行 B3 回归、案例导出与可视化。无联网调用。"""
from service import *
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from html import escape
from unittest.mock import patch
from statistics import median
from bridge import digest
def read(name):return json.loads((B/name).read_text(encoding='utf-8-sig'))
def save(name,x):(B/name).write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
checks=[]
def check(name,actual,expected):
    if actual!=expected:raise AssertionError((name,actual,expected))
    checks.append([name,actual])
def run(q):return search(parse(q))
def rejects(fn):
    try:fn()
    except ValueError:return True
    return False
q='采煤机用的，抗张不能低于9兆帕。还有一条，体积电阻率也得至少达到10^14 Ω·m'
draft=read('GPT示例.json')
card=dispatch('/import',dict(text=q,draft=draft))['card']
y=search(card)
check('GPT 手工导入后共同样品',y['matches'][0]['ids'],['A2597','A2599'])
check('本地跨句复核',run(q)['matches'],y['matches'])
check('伪引用拒收',rejects(lambda:dispatch('/import',dict(text='拉伸',draft=draft))),True)
check('禁止额外字段',rejects(lambda:dispatch('/import',dict(text=q,draft=dict(draft,score=100)))),True)
check('或选拆分',rejects(lambda:run('拉伸≥9MPa或拉伸≤5MPa')),True)
check('混合否定',rejects(lambda:run('不能不充油，拉伸≥9MPa')),True)
check('边界遗漏',rejects(lambda:run('拉伸不低于九兆帕')),True)
for text,count in [('150℃70h老化后拉伸强度',21),('150℃7h老化后拉伸强度',0),('175℃70h老化后拉伸强度',0),('压力0.6MPa击穿场强',2),('压力0MPa击穿场强',1),('压力0.06MPa击穿场强',0)]:
    check(text,len(run(text)['groups'][0]),count)
diff=run('乙烯含量，ENB，门尼ML(1+4)125℃')['handoff']['reviews']
check('全表差异组',len(diff),17)
check('核实后存在不同值',sum(r['status']=='冲突' for r in diff),1)
check('单侧暂缓',run('KEP210 ENB')['handoff']['reviews'][0]['status'],'暂缓待核')
check('偏好不得挽救违反',run('采煤机拉伸≥999MPa，优先电阻率≥1e16Ω·cm')['matches'],[])
check('国产来源缺证',run('必须国产')['matches'],[])
check('查值同源样品不可拼接',run('吉林4045拉伸≥19.9MPa，硬度≥75')['matches'],[])
with patch('service.llm',return_value={'summary':'绝对合格','ids':[7]}):
    check('有编号但无对应原句','不可用' in dispatch('/summary',card)['summary'],True)
check('分句老化工况',len(run('老化后拉伸强度，150℃70h')['groups'][0]),21)
check('漏项拦截',run('拉伸≥9MPa，耐电痕必须达到3级')['matches'],[])
with patch.dict(os.environ,{'OPENAI_API_KEY':'test','EPDM_MODEL':'test'},clear=True),patch('urllib.request.build_opener') as op:
    op.return_value.open.return_value.__enter__.return_value.read.return_value=json.dumps(dict(choices=[dict(message=dict(content=json.dumps(draft)))])).encode()
    check('模拟结构化响应',dispatch('/parse',dict(text=q,online=True))['status'],'在线草稿')
    body=json.loads(op.return_value.open.call_args.args[0].data)
    check('严格结构',body['response_format']['json_schema']['strict'],True)
    check('仅发送原句',json.loads(body['messages'][1]['content']),q)
cases={'矿缆':y,'冲突':run('3722P 门尼 ML(1+4)125℃≤19'),'跨样品':run('吉林4045拉伸≥19.9MPa，硬度≥75'),'缺证':run('中间接头 4725P 50℃ 导热率'),'偏好':run('必须非充油，优先耐热老化')}
for name,item in cases.items():
    path=B/('C输入_'+name+'.json')
    save(path,item)
    replay(path)
    h=item['handoff']
    for arr in h['matrix'].values():
        for t in arr:
            assert not set(t['hit'])&set(t['miss'])
            assert set(t['hit']+t['miss'])<=h['records'].keys()
def timed(_):
    t=perf_counter()
    assert search(card)==y
    return round(1000*(perf_counter()-t),2)
with ThreadPoolExecutor(4) as pool:times=list(pool.map(timed,range(32)))
modes=['关键词','语义','混合','扩展混合']
rows=[]
for text,k in read('新增问题.json'):
    tops=[next((d['id'] for d in rank(text,m)),None) for m in modes]
    rows.append([text,k,*tops,run(text)['unknown']])
scores=[sum(v[i]==v[1] for v in rows[:20]) for i in range(2,6)]
bad=sum(v[5]!=None for v in rows[20:])
guard=sum(v[-1] for v in rows[20:])
save('B3实验记录.json',dict(checks=checks,columns=['问题','摘要目标',*modes,'超范围提示'],rows=rows,latency_ms=times,hashes=y['handoff']['sha256'],inputs={n:digest(B/n) for n in ['GPT示例.json','新增问题.json','b3.py','app.html','audit.py']}))
print(len(checks),scores,bad,guard)
def bars(names,values,total):
    return ''.join(f'<div class="bar"><span>{name}</span><div><i style="width:{100*v/total}%"></i></div><b>{v}/{total}</b></div>' for name,v in zip(names,values))
def table(data):
    return '<div class="scroll"><table>'+''.join('<tr>'+''.join('<td>'+escape(str(v) if v is not None else '—')+'</td>' for v in row)+'</tr>' for row in data)+'</table></div>'
html=f"""<!DOCTYPE html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>B3 · 证据交接审阅</title>
<style>*{{box-sizing:border-box}}body{{margin:25px auto;padding:0 3%;max-width:1130px;font:15px/1.65 Microsoft YaHei,sans-serif;color:#133748;background:#eef3f5}}header,article{{padding:22px 26px;border-radius:13px;background:white;margin:8px 0}}header{{background:#103649;color:white}}header small{{color:#86e4cd;letter-spacing:2px}}h1,h2,p{{margin:5px 0 10px}}h2{{font-size:18px}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.bar{{display:grid;grid-template-columns:6em 1fr 3em;gap:7px;margin:12px 0;align-items:center}}.bar div{{background:#e6eeef;border-radius:4px}}i{{display:block;height:15px;background:#148577;border-radius:4px}}.bar:last-of-type i{{background:#19547a}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;min-width:560px}}td{{padding:6px;border-bottom:1px solid #dde9ea}}summary{{cursor:pointer;color:#08675c}}strong{{color:#a54c15}}@media(max-width:780px){{.grid{{display:block}}article,header{{padding:16px}}h1{{font-size:22px}}}}</style>
<header><small>EPDM　 /　B3　 ·　2026.12.14</small><h1>同一试样同时过线的只有 1 个牌号</h1>采煤机基础配方案例　·　9 个牌号键　·　只核对两项门槛　·　不代表附件或整机合格</header>
<div class="grid"><article><h2>01　两项条件分别筛选，再取交集</h2>
{bars(['拉伸强度','体积电阻率','同样品交集'],[len(a) for a in y['groups']]+[len(y['matches'])],9)}
<p>门槛为 9 MPa 和 10¹⁶ Ω·cm，均含等号。2032PM 的记录为 13.5 MPa 和 1.9 × 10¹⁶ Ω·cm。</p>
<strong>M 表 2 · A2597 / A2599</strong>　试片方法适用性待核。门槛仅用于演示。</article>
<article><h2>02　新增中英文问题的首位命中</h2>
{bars(modes,scores,20)}
<p>10 条摘要，每项 2 题。语义使用人工概念词表。题目与词表由同一方编写，只能说明本组覆盖。</p></article></div>
<article><h2>03　查到相关文章，仍可能无法回答问题</h2>
<p>8 道无依据题中，扩展混合有 <strong>{bad} 道</strong>返回相关片段。新增范围词提示覆盖 {guard}/8，保留定位并停用在线摘录。该规则已看过题目，需要独立盲测。</p>
<details><summary>展开 28 题结果　·　编号 0 至 9，横线表示无匹配</summary>{table([['问题','目标',*modes,'未知提示']]+rows)}</details></article>
<article><h2>04　从需求到任务 C</h2>原句 → 本地或 GPT 草稿 → 人工确认 → 量纲与边界校验 → 逐条查证 → 同样品交集 → JSON 复算
<p>原有 43 项回归，新增 {len(checks)} 项检查，5 个交接案例。4 线程重复 32 次本地矿缆检索，中位 {median(times):.1f} ms，P95 为 {sorted(times)[30]:.1f} ms。计时不含网页、网络与 GPT。</p>
<details><summary>展开新增检查与实际值</summary>{table(checks)}</details></article>
<article><h2>05　进入排序前仍需补什么</h2>17 组差异中，两条暂缓原文出现不同值的有 1 组。其余需核对版本、方法和分母。直流中间接头目前仅有 1 个牌号键的热学记录，不能据此开展五维工程排序。在线服务使用模拟响应验证，尚无真实 API 性能数据。</article></html>"""
(B/'B3审阅.html').write_text(html,encoding='utf8')
