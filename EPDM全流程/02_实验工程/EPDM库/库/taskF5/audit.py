from core import *
import matplotlib,numpy as np,pypdfium2 as pdf,platform,zipfile,re,xml.etree.ElementTree as ET
from PIL import Image
index=read('图表索引.json');doc=pdf.PdfDocument(str(P/'研究图集.pdf'))
assert len(doc)==len(index)==len(set(v['id'] for v in index))==28
files=[];sources=set()
for i,x in enumerate(index):
 for src in x['source'].split(' + '):
    f=P.parent/src;assert f.is_file(),f
    sources.add(f)
 key=x['id'];base='figures/'+key
 for ext in ('.png','.svg','.pdf','.csv'):
    n=base+ext;assert (P/n).stat().st_size;files.append(n)
 assert len(csvin(base+'.csv'))>0
 ET.parse(P/(base+'.svg'))
 with Image.open(P/(base+'.png')) as im:assert im.width==3000 and round(im.info['dpi'][0])==300
 p=doc[i];assert np.std(p.render(scale=.5).to_numpy())>5
 assert key in p.get_textpage().get_text_bounded().replace(' ','')
assert len(read('浏览器回归.json')['checks'])==34 and len(read('D2验收.json')['checks'])==62
assert all(x['semantic'] and x['correct'] for x in read('本机评分.json')) and len(read('本机评分.json'))==24
rr=read('执行核对.json')
assert len(rr)==96 and sum(x['agreed'] for x in rr)==27 and sum(x['strict'] for x in rr)==47
assert all(x['auto']==x['grades']==None for x in rr if x['ask'])
assert len(csvin('figures/T04.csv'))==3840
for r in read('附件.json')['terminal']:
 assert abs(max(float(x['field_kV_mm']) for x in csvin('figures/T04.csv') if x['material']==r['name'])-r['peaks'][1])<1e-8
assert sum(int(r['观测行数']) for r in csvin('figures/A01.csv'))==725
assert len(csvin('figures/J01.csv'))==21
assert all(t['passed']==(t['field']>=100 and t['conductivity']>=.17) for t in read('附件.json')['joint'])
assert all((P/link).exists() for md in P.glob('*.md') for link in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf-8-sig')) if not link.startswith('http'))
assert len(re.findall('<img ',(P/'研究图集.html').read_text(encoding='utf8')))==28
files+=['图注与解释.md','图表索引.json','研究图集.html','研究图集.pdf','历史图像清单.csv','F5智能选型.html','README.md','后续工作.md','外测模板.csv','解析解校验.csv','有限元复算.csv','附件.json','浏览器回归.json','本机回归.json','执行核对.json','本机评分.json','D2验收.json','test.cjs','page.html','reproduce.ps1']+[f.name for f in P.glob('*.py')]
for n in ['epdm/manager.py','epdm/assets/manage.html','taskD/compiler.cjs','taskD/engine.js','taskD/D2快照.json','taskF4/逐题.json','taskE/分组需求与参考答案.json']:sources.add(P.parent/n)
write('F5验收.json',dict(python=platform.python_version(),matplotlib=matplotlib.__version__,numpy=np.__version__,figures=len(index),D2=62,F5=34,history=96,service=24,sha256={n:sha(n) for n in files},inputs={str(n.relative_to(P.parent)):sha(n) for n in sorted(sources)}))
with zipfile.ZipFile(P/'F5系统与图集.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in files+['F5验收.json']:z.write(P/n,n)
with zipfile.ZipFile(P/'F5系统与图集.zip') as z:assert z.testzip() is None
print('PASS',len(files)+1,'files')
