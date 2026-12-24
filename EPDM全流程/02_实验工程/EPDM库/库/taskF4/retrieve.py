from prepare import *
import urllib.request as u,time,re
from concurrent.futures import ThreadPoolExecutor
urls=load('../taskF2/原文链接.json')
urls['P']=next(s['url'] for s in load('../taskF3/补访.json') if s['doc']=='P2')
urls['T']='https://html.rhhz.net/dlgcjs/HTML/220330418.html'
prior=load('../taskF3/获取记录.json')+load('../taskF3/补访.json')
def visit(k):
 s=time.perf_counter()
 v=dict(doc=k,url=urls[k],prior=(1+int(any(q.get('pages') and q['doc'] in (k,k+'2') for q in prior)))/3 if k!='T' else None,human_seconds=None)
 try:
    with u.urlopen(u.Request(urls[k],headers={'User-Agent':'EPDM academic document review/1.0'}),timeout=16) as f:
        data=f.read(18000000);v.update(status=f.status,bytes=len(data),sha=hashlib.sha256(data).hexdigest())
    if k=='T':
        html=data.decode('utf8','replace')
        (R/'terminal.html.txt').write_bytes(data)
        v['ok']='0.25' in html and 'EPDM' in html
    else:v['ok']=any(q['sha256']==v['sha'] for q in load('../taskF2/本地核读记录.json') if q['doc']==k)
 except Exception as e:v.update(error=str(e),ok=False)
 v['seconds']=round(time.perf_counter()-s,3);print(k,v['ok'],v['seconds'],flush=True);return v
if __name__=='__main__':
 t=time.perf_counter()
 with ThreadPoolExecutor(3) as pool:r=list(pool.map(visit,['M','P','C','Z','E','S1','S2','T']))
 write('visits.json',dict(wall=time.perf_counter()-t,rows=r))

