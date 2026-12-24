from pathlib import Path as P
import shutil,csv,hashlib,json,re,os
import sys
scripts=P(__file__).resolve().parent
sys.path.insert(0,str(scripts.parent))
from 复现 import plan
os.chdir(scripts.parent)
g=P('01_复现指南');g.mkdir(exist_ok=True)
base=P('02_实验工程/EPDM库/库')
run=P('04_复现记录/20261218_162547')
fig=P('05_论文原图')
def read(p):return P(p).read_text(encoding='utf-8-sig')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if run.exists():
 for f in ['运行日志.txt','状态.json','EPDM库/库/检索实测.json']:shutil.copy2(run/f,g)
 files='research/results/grade_holdout.csv taskE/评价汇总.json taskF/语言汇总.json taskF/补证汇总.json taskF2/模型核验.json taskF2/文献实验.json taskF3/策略.json taskF4/动态策略.json taskF5/有限元复算.csv taskF5/执行核对.json taskF5/本机评分.json taskF4/语言.json taskF3/语言.json evidenceA/观测台账.csv evidenceA/batch2/第二批观测.csv'.split()
 files+=[p.relative_to(base).as_posix() for p in sorted((base/'taskF5/论文原图/PNG').glob('*.png'))]
 assert len(files)==43
 with (g/'复现比对.csv').open('w',encoding='utf-8-sig',newline='') as out:
  w=csv.writer(out);w.writerow(['相对库路径','归档SHA256','复现SHA256','一致'])
  for f in files:
   a,b=sha(base/f),sha(run/'EPDM库/库'/f)
   w.writerow([f,a,b,a==b]);assert a==b,f
status=json.loads(read(g/'状态.json'))
assert len(status)==44 and all(not s[-1] for s in status)
meta=json.loads(read(fig/'索引.json'))
assert len(meta)==28
for v in meta:
 a=fig/'数据'/(v['title']+'.csv')
 b=base/'taskF5/figures'/(v['id']+'.csv')
 assert sha(a)==sha(b)==v['sha256'],a
 assert sha(fig/'PNG'/(v['title']+'.png'))==sha(base/'taskF5/论文原图/PNG'/(v['title']+'.png'))
print('44+43+28 OK')
(g/'requirements.txt').write_text('numpy==2.3.5\nmatplotlib==3.11.2\npillow==13.0.0\npypdf==6.21.4\npypdfium2==5.13.0\nopenpyxl==3.1.5\n',encoding='utf8')
s=read(scripts/'报告正文.md')+'\n\n'+re.sub(r'### 3\.(\d+)',lambda m:'### 3.'+str(int(m[1])-1),read(scripts/'报告续.md'))
s=s.replace('按 T01 图例对应顺序','按 EPDM、EPDM-TAIC、EPDM-TMPTMA、EPDM-HAV2 顺序')
s=s.replace('## 1　','[直接看复现步骤](01_复现指南/如何复现.md) · [全文件清单](03_文件索引/全文件清单.csv) · [28 幅原图 PDF](05_论文原图/论文原图合集.pdf)\n\n## 1　')
guide=read(scripts/'复现说明.md')+'\n\n|参数|工程内工作目录|执行顺序|\n|---|---|---|\n'
for k,(folder,steps) in plan.items():
 guide+=f"|{k}|{folder}|"+' → '.join(steps).replace('TEST','检索验收.cjs').replace(' PY','（传入 Python 路径）')+'|\n'
(g/'如何复现.md').write_text(guide.replace('](01_复现指南/','](').replace('](02_','](../02_').replace('](03_','](../03_').replace('](05_','](../05_').replace('](复现.py)','](../复现.py)'),encoding='utf8')
s+='\n\n'+guide+'\n\n## 5　论文图表结构与逐图结果\n\nA01 至 D01 展示数据、检索和排序。E01、E02 比较筛选与返回数量。F01 至 F13 追踪语言、预算和来源差异。T 为终端求解，J 为接头联合筛选，V 为浏览器回放。每图下方保留作图数据字段和来源。编号沿用实验档案。\n\n'
for v in sorted(meta,key=lambda x:x['id']):
 t=v['title']
 fields=next(csv.reader(read(fig/'数据'/(t+'.csv')).splitlines()))
 src='、'.join(f'[{f}]({(base/f).as_posix()})' if (base/f).is_file() else f for f in v['source'].split(' + '))
 s+=f"""### {v['id']}　{t}

{v['kind']}　｜　{v['subtitle']}

![{t}]({fig}/PNG/{t}.png)

{v['meaning']} {v['limit']}

[作图数据]({fig}/数据/{t}.csv)（{'、'.join(fields)}） · [矢量图]({fig}/SVG/{t}.svg) · [PDF]({fig}/PDF/{t}.pdf)

依据　{src}

"""
P('实验总报告.md').write_text(s,encoding='utf8')
for doc in [P('实验总报告.md'),g/'如何复现.md',*P('03_文件索引').glob('*.md')]:
 from urllib.parse import unquote
 bad=[a for a in re.findall(r'\]\(([^\n]*?)\)(?=\s|$|[。），（、。；])',read(doc)) if not a.startswith('http') and not (doc.parent/unquote(a.strip('<>'))).exists()]
 if bad:print(doc,len(bad),bad[:2])
