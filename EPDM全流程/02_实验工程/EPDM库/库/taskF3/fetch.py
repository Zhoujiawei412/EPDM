import json,urllib.request as u,time,hashlib,concurrent.futures as cf,io
from pathlib import Path
from pypdf import PdfReader
P=Path(__file__).resolve().parent
urls=json.loads((P/'../taskF2/原文链接.json').read_text(encoding='utf8'))
def get(k):
 t=time.perf_counter();r=dict(doc=k,url=urls[k])
 try:
    with u.urlopen(u.Request(urls[k],headers={'User-Agent':'EPDM academic document review/1.0'}),timeout=14) as f:
        data=f.read(18000000);r.update(status=f.status,final=f.url,bytes=len(data),sha=hashlib.sha256(data).hexdigest())
    r['pdf']=data.startswith(b'%PDF')
    if r['pdf']:
        r['pages']=len(PdfReader(io.BytesIO(data)).pages)
        (P/(k+'.pdf')).write_bytes(data)
    else:r['error']='非 PDF，需另核全文'
 except Exception as e:r['error']=str(e)
 r['seconds']=round(time.perf_counter()-t,4)
 print(k,r.get('error','OK'),r['seconds'],flush=True);return r
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as pool:rows=list(pool.map(get,urls))
 (P/'获取记录.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
