from pathlib import Path
import hashlib,csv,json,shutil,urllib.parse
R=Path(__file__).resolve().parent.parent;src=R/'02_实验工程';k=src/'EPDM库/库'
out=R/'03_文件索引';out.mkdir(exist_ok=True)
dest=R/'05_论文原图'
if not dest.exists():shutil.copytree(k/'taskF5/论文原图',dest)
def group(f):
 q=f.relative_to(src).parts
 if q[0]=='EPDM文献':return '00_文献原件'
 if q[1]=='说明':return '00_任务与背景'
 t=q[2]
 return {'epdm':'01_检索系统','data':'01_检索系统','tests':'01_检索系统','research':'02_前期建模','evidenceA':'A2_第二批证据' if len(q)>3 and q[3]=='batch2' else 'A1_证据整理','taskF':'F1_语言与补证','taskF2':'F2_文献复核','taskF3':'F3_成本与消融','taskF4':'F4_动态与确认','taskF5':'F5_系统与校验','taskB':'B_需求解析','taskC':'C_筛选与排序','taskD':'D_系统集成','taskE':'E_对照评价'}.get(t,'01_检索系统')
def kind(f):
 if f.suffix in ['.py','.ps1','.cmd','.js','.cjs','.mjs','.css','.in']:return '1_代码与启动'
 if 'cache' in f.parts or 'raw' in f.parts or 'EPDM文献' in f.parts:return '2_原始资料与缓存'
 if f.suffix.lower() in ['.db','.sqlite','.json','.csv','.npz','.tsv','.xlsm','.txt']:return '3_实验数据与结果'
 return '4_报告页面与图像'
rows=[];files={}
for f in sorted(src.rglob('*')):
 if not f.is_file() or f.name.endswith(('-shm','-wal','.pyc')):continue
 g=group(f);c=kind(f);p=f.relative_to(src).as_posix()
 rows.append([g,c,p,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest()])
 files.setdefault(g,{}).setdefault(c,[]).append(p)
with (out/'全文件清单.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 w=csv.writer(stream);w.writerow(['实验阶段','类别','相对于02_实验工程','字节','SHA256']);w.writerows(rows)
for g,cats in files.items():
 doc=['# '+g,'按用途查找，点击路径打开工程中的对应文件。']
 for c,l in sorted(cats.items()):
    doc+=['## '+c]+[f'- [{p}](../02_实验工程/{urllib.parse.quote(p,safe="/")})' for p in l]
 (out/(g+'.md')).write_text('\n\n'.join(doc),encoding='utf8')
print(len(rows),len(files))
links=['<!doctype html><meta charset=utf-8><title>EPDM 检索与实验</title><style>body{max-width:840px;margin:5% auto;background:#f4f7f8;font:17px/1.7 Microsoft YaHei,sans-serif;color:#153249;padding:18px}a{display:block;color:#006b62;text-decoration:none;font-weight:bold}section{background:white;padding:16px 25px;border-radius:10px;margin-bottom:10px}p{margin:0;font-size:15px}</style><h1>EPDM 检索与实验</h1>']
for file,n,s in [('EPDM检索器.html','查牌号与原胶结构','支持参数表与详情卡切换。输入 3722P，点「在全库中查找」，再点牌号卡片。'),('taskF5/F5智能选型.html','核对接头、终端与试片条件','离线可调整温度和门槛，浏览历史草稿，手工确认后执行。'),('taskD/D2离线选型.html','多指标选型与证据分类','查看原胶门尼、零充油条件、候选状态与原文编号。'),('taskB/需求与证据检索.html','历史离线证据查询','中文自然语言入口请双击同目录的「启动中文查证.cmd」。'),('research/results/EPDM检索器_含需求匹配.html','查看前期预测与留出验证','预测仅用于研究。')]:
 assert (k/file).exists()
 links.append(f'<section><a href="02_实验工程/EPDM库/库/{file}">{n} ↗</a><p>{s}</p></section>')
links.append('<p>完整操作方法见同目录的《实验总报告.md》。在线管理和中文查证分别通过两个启动文件打开。</p>')
(R/'打开检索工具.html').write_text(''.join(links),encoding='utf8')
for name,command in [('启动中文查证','cd /d "%~dp002_实验工程\\EPDM库\\库\\taskB"\ncall 启动任务B.cmd'),('启动资源管理','cd /d "%~dp002_实验工程\\EPDM库\\库"\ncall 启动资源库管理.cmd'),('一键复现','cd /d "%~dp0"\nset "PY=%USERPROFILE%\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\python\\python.exe"\nif not exist "%PY%" set "PY=python"\n"%PY%" -X utf8 复现.py 全部\nif errorlevel 1 (echo FAILED) else (echo PASS)\npause')]:
 (R/(name+'.cmd')).write_text('@echo off\nchcp 65001 >nul\n'+command+'\n',encoding='utf8')

