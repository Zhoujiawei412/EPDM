from pathlib import Path
import json,time,re,hashlib,io,csv
import pypdfium2 as pdf
from pypdf import PdfReader
P=Path(__file__).resolve().parent
cache=P.parent/'evidenceA/batch2/cache'
lit=P.parents[2]/'EPDM文献'
def locate(s):return next(lit.rglob(s))
sources={'L':locate('Li 等 - 2022*'),'Z':locate('*compositionally gradient*'),'M':locate('张洪强*'),'E':cache/'0ac607c909c3ca26/body','S1':cache/'b1c5ce241eb558b8/body','S2':cache/'df6f5bb4241e1596/body'}
sources.update({'P':locate('*潜油泵*.pdf'),'C':cache/'3afbaee19f64d8a5/body'})
def text(p):
 d=PdfReader(io.BytesIO(p.read_bytes()))
 return [t.extract_text() or '' for t in d.pages]
def view(k,i,scale=1):
 f=pdf.PdfDocument(sources[k].read_bytes())
 img=f[i-1].render(scale=scale).to_pil()
 img.save(P/f'{k}{i}.png')
if __name__=='__main__':
 for k,p in sources.items():
    pages=text(p)
    print(k,len(pages))
    for i,s in enumerate(pages,1):
        if re.search('MV/mm|Table 4|Table4|17.6|EP 57|3722P|0.142|5 kV/mm|45 kV/mm|Oil Grade|5206|505A',s):
            print(i,' '.join(re.findall(r'.{0,16}(?:MV/mm|17\.6|EP 57|3722P|0\.142|45 kV/mm|Oil Grade|5206|505A).{0,24}',s)[:3]))

