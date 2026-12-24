import json,hashlib,csv,zipfile,re,xml.etree.ElementTree as et
from pathlib import Path
from PIL import Image
import pypdfium2 as pdf
P=Path(__file__).resolve().parent
data=json.loads((P/'索引.json').read_text(encoding='utf8'))
md=['# EPDM 选型研究图题与解读','本版图内只保留数据图形、坐标轴、单位、必要的分组标识、图例和色标。图题取自文件名。下列编号仅用于与 F5 原记录对照。','PNG 为 300 dpi 白底原图，PDF 和 SVG 为矢量图。点击各图下的格式名可打开对应文件。[翻阅全部图片](论文原图合集.pdf)。','## 原始记录与实验范围','本版只重绘已有数据。文献图值、程序回放、模拟和材料试验的含义不同，不能相互替代。[接头配方原文](https://doi.org/10.1049/hve2.12502)见图 8–10，[终端电导率来源](https://www.mdpi.com/2073-4360/11/12/2083)见图 3b。','## 绘图复现','保留数据目录与索引，运行 `python 绘图.py`。需要 Matplotlib 和 NumPy。默认读取微软雅黑，也可用环境变量 EPDM_FONT 指定中文字体。T04 的三角形按照原始网格编号重建，绘图前会校验单元中心坐标。']
book=pdf.PdfDocument(str(P/'论文原图合集.pdf'))
assert len(data)==len(book)==28
files=['绘图.py','索引.json','论文原图合集.pdf','图题与解读.md']
for i,v in enumerate(data):
 t=v['title'];k=v['id'];links=[]
 for ext in ['PNG','PDF','SVG','CSV']:
    n=('数据' if ext=='CSV' else ext)+'/'+t+'.'+ext.lower()
    files.append(n);links.append(f'[{ext}]({n})')
    f=P/n;assert f.is_file()
    if ext=='CSV':
        assert hashlib.sha256(f.read_bytes()).hexdigest()==v['sha256']
        assert f.read_bytes()==(P.parent/'figures'/(k+'.csv')).read_bytes()
    if ext=='PNG':
        with Image.open(f) as im:assert round(im.info['dpi'][0])==300;im.verify()
    if ext=='SVG':et.parse(f)
 p=book[i];s=p.get_textpage().get_text_bounded()
 assert all(x not in s for x in [t,v['subtitle'],v['limit'],v['meaning'],v['kind']]),k
 md.extend([f'## {k}　{t}','　'.join(links),v['subtitle'],v['meaning'],v['limit'],f"**数据类型**　{v['kind']}　　**项目来源**　`{v['source']}`"])
 if k=='T04':md.append('采用 200 kV 等温轴对称模型，网格参数 n = 20。在 r > 37 mm 且 40 ≤ z ≤ 100 mm 的 EPDM 区域显示单元场强。参考电导率取自 50 ℃、10 kV/mm 的图读值。')
 if k=='J01':md.append('两条虚线对应选定的下限。颜色与点形区分配方，三个温度下的图例相同。均质 20% 在 50 ℃ 的标注值为 103.3 kV/mm 和 0.174 W/(m·K)。')
(P/'图题与解读.md').write_text('\n\n'.join(md),encoding='utf8')
with zipfile.ZipFile(P.parent/'EPDM论文原图.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in files:z.write(P/n,n)
with zipfile.ZipFile(P.parent/'EPDM论文原图.zip') as z:assert z.testzip() is None
for start in range(0,28,12):
 sheet=Image.new('RGB',(1020,900),'#e1e7e9')
 for i in range(min(12,28-start)):
    im=book[start+i].render(scale=.75).to_pil()
    im.thumbnail((334,219));sheet.paste(im,((i%3)*340,(i//3)*225))
 sheet.save(P/('校样'+str(start)+'.png'))
print('Verified',len(files))
