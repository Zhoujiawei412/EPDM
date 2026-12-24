from documents import *
from questions import save
snap=json.loads((P.parent/'taskD/D2快照.json').read_text(encoding='utf8'))
Z='https://doi.org/10.1049/hve2.12502'
MI='https://jp.mitsuichemicals.com/content/dam/mitsuichemicals/sites/mci/documents/service/product/mitsui-ept_brand_01.pdf.coredownload.inline.pdf'
DOW=snap['evidence']['A2690']['网址']
links={k:next(o['网址'] for i in snap['ids'] if (o:=snap['evidence'][i])['来源']==v) for k,v in [('M','M'),('P','P'),('C','C'),('L','L')]}
links.update({'Z':Z,'D':DOW,'MI':MI})
for k in ['S1','S2','E']:
 links[k]=json.loads((sources[k].parent/'record.json').read_text(encoding='utf8'))['url']
# Figure labels as printed. No coordinate digitisation. H20 repeated panels collapsed.
matrix=[
['未填充', [146,121.3,106.1],[.142,.146,.155],2.23,261.79],
['均质 10%', [128.7,109.3,97.5],[.165,.163,.170],2.74,315.24],
['均质 20%', [116.9,103.3,91.9],[.173,.174,.177],3.06,298.02],
['均质 30%', [107.8,91.8,81.5],[.205,.219,.212],3.31,271.46],
['FGM 30-20-10',[102.7,91.34,80.81],[.187,.189,.190],3.32,266.37],
['FGM 10-30-10',[108.4,93.86,82.77],[.179,.177,.187],2.93,363.71],
['FGM 30-10-30',[109.1,97.88,85.61],[.181,.182,.188],3.75,326.01]]
pages={'Z':[9,10,11,12],'M':[2],'P':[3],'C':[3],'E':[1],'S1':[1],'S2':[1],'L':[3,7,8]}
def register():
 rows=[]
 for j,(name,eb,lam,s,a) in enumerate(matrix):
    def put(m,u,v,fig,t='',old=''):
        rows.append([f'F2Z{len(rows)+1:02}',name,m,t,u,v,fig,old,Z])
    for i,t in enumerate([30,50,70]):put('直流特征击穿场强','kV/mm',eb[i],'p754 图8' if j<4 else 'p755 图9',t)
    for i,t in enumerate([30,50,70]):
        old=f'R2-027{j+1}' if j<4 and not i else ''
        if old:assert float(snap['evidence'][old]['标准值'])==lam[i]
        put('导热率','W/(m·K)',lam[i],'p756 图10a' if j<4 else 'p756 图10b',t,old)
    put('拉伸强度','MPa',s,'p757 图11b' if j<4 else 'p757 图11d')
    put('伸长率（原图 Tear elongation）','%',a,'p757 图11b' if j<4 else 'p757 图11d')
 with (P/'接头证据增补.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['编号','配方方案','指标','试验温度 ℃','单位','图中标注值','原文定位','原库重合编号','来源']);w.writerows(rows)
 save('附件数据.json',matrix)
 trace=[]
 for k,p in sources.items():
    b=p.read_bytes();t=time.perf_counter();doc=pdf.PdfDocument(b)
    lengths=[]
    for j in pages[k]:
        page=doc[j-1];tp=page.get_textpage()
        lengths.append(len(tp.get_text_bounded()))
    ms=(time.perf_counter()-t)*1000
    trace.append(dict(doc=k,url=links[k],path=str(p.relative_to(P.parents[2])),sha256=hashlib.sha256(b).hexdigest(),pages=pages[k],totalPages=len(doc),chars=lengths,read_ms=ms))
 save('本地核读记录.json',trace)
 save('原文链接.json',links)
 print([(r['doc'],round(r['read_ms'],2)) for r in trace])
if __name__=='__main__':register()
