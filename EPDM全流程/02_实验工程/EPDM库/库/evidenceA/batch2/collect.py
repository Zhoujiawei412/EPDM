from pathlib import Path
import csv,json,hashlib,time,sys,datetime,urllib.parse as up,concurrent.futures as cf
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parents[1]))
from epdm.crawl import robots_ok,fetch
urls={r['路径或网址'] for r in csv.DictReader((B.parent/'来源清单.csv').open(encoding='utf-8-sig')) if r['路径或网址'].startswith('https://') and r['来源']!='17'}
urls.update(["https://patents.google.com/patent/CN1783359A/zh","https://patents.google.com/patent/CN115132420A/zh","https://patents.google.com/patent/CN114835977A/zh","https://patents.google.com/patent/CN102161801B/zh","https://patents.google.com/patent/CN117624796A/zh","https://patents.google.com/patent/CN121748047B/zh","https://patents.google.com/patent/CN106854313A/zh","https://patents.google.com/patent/CN116589797A/en","https://patents.google.com/patent/CN105255022B/zh","https://patents.google.com/patent/CN105802023A/zh","https://patents.google.com/patent/CN102516675A/zh","https://patents.google.com/patent/CN102702624A/en"])
urls.update(['https://patents.google.com/patent/EP1192624B1/en','https://publications.rwth-aachen.de/record/1023804/files/1023804.pdf','https://www.mdpi.com/1996-1073/14/17/5401','https://www.mdpi.com/2073-4360/11/12/2083','https://www.mdpi.com/2073-4360/14/21/4625'])
for q in ['EPDM XLPE HVDC cable joint','EPDM breakdown cable accessories','EPDM thermal conductivity electrical insulation','EPDM aging cable termination']:
    urls.add('https://api.openalex.org/works?search='+up.quote(q)+'&filter=is_oa:true&per_page=75')
    urls.add('https://api.crossref.org/works?query.bibliographic='+up.quote(q)+'&rows=75&select=DOI,title,URL')
hosts={}
for u in sorted(urls):hosts.setdefault(up.urlsplit(u).netloc,[]).append(u)
def crawl(group):
    for url in group:
        key=hashlib.sha256(url.encode()).hexdigest()[:16]
        path=B/'cache'/key
        path.mkdir(exist_ok=True,parents=True)
        if (path/'record.json').exists() and (path/'body').exists():continue
        try:
            ok=robots_ok(url,8)
            data=None
            msg='robots不可达' if ok is None else 'robots禁止'
            if ok:
                time.sleep(1.1)
                data,status,info=fetch(url,cache_dir=str(path),timeout=18,retries=0,use_cache=False)
                msg=str(status)+' '+info
            if data:(path/'body').write_bytes(data)
        except Exception as ex:msg=str(ex);data=None
        rec=dict(key=key,url=url,date=datetime.datetime.now().astimezone().isoformat(),status=msg,sha=hashlib.sha256(data).hexdigest() if data else '',size=len(data or b''))
        (path/'record.json').write_text(json.dumps(rec),encoding='utf8')
        print(key,msg,url[:65],flush=True)
        time.sleep(1.1)
if __name__=='__main__':
    print(len(urls),'targets')
    with cf.ThreadPoolExecutor(6) as pool:list(pool.map(crawl,hosts.values()))
