from pathlib import Path
import sys,time,hashlib,subprocess,csv,re,datetime
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parents[1]))
from epdm.crawl import robots_ok,fetch
cache=B/'cache'
cache.mkdir(exist_ok=True)
targets={
'Dow':'https://www.dow.com/documents/265/265-11001-01-nordel-epdm-product-selection-guide.pdf?iframe=true',
'Dow2014':'https://www.cheminno.co.th/wp-content/uploads/2018/file/dow_nordel/Brochure-NORDEL.pdf',
'EV':'https://jwc.cwc.net.cn/cn/article/pdf/preview/10.16105/j.dxdl.1672-6901.202202005.pdf',
'Joint':'https://www.mdpi.com/2673-4591/140/1/66',
'Thermal':'https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/hve2.12366'}
with (B/'采集日志.csv').open('a',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    if not f.tell():w.writerow('时间 代号 URL 状态 SHA256 版面线索'.split())
    for key,url in targets.items():
        ok=robots_ok(url,timeout=9)
        data=None
        msg='robots禁止' if ok is False else 'robots不可达'
        if ok:
            time.sleep(1.2)
            data,status,msg=fetch(url,cache_dir=str(cache),timeout=20,retries=0)
            msg=str(status)+' '+msg
        digest=hint=''
        if data:
            digest=hashlib.sha256(data).hexdigest()
            if data.startswith(b'%PDF'):
                raw=subprocess.run(['pdftotext','-layout','-enc','UTF-8','-','-'],input=data,stdout=subprocess.PIPE,check=True).stdout.decode()
                (cache/(key+'.txt')).write_text(raw,encoding='utf8')
                hint='PDF '+str(len(raw))+' chars '+' '.join(sorted(set(re.findall(r'HVA\s*#2|PDM-75|265-11001[\w-]+|3722P|4725P',raw))))
            else:hint='HTML 待核 '+str(len(data))
        print(key,msg,hint,flush=True)
        w.writerow([datetime.datetime.now().astimezone().isoformat(),key,url,msg,digest,hint])
        f.flush()
