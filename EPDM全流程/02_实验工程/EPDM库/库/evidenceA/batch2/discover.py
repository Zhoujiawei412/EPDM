from collect import *
import re
refs={}
for path in sorted((B/'cache').glob('*/body')):
    try:a=json.loads(path.read_bytes())
    except (ValueError,UnicodeError):continue
    for paper in a.get('results',[]) or a.get('message',{}).get('items',[]) if isinstance(a.get('message',{}),dict) else []:
        title=paper.get('title') or ''
        if isinstance(title,list):title=title[0]
        doi=re.sub('https?://doi.org/','',paper.get('doi') or paper.get('DOI') or '').lower()
        if not doi:continue
        pdf=(paper.get('best_oa_location') or {}).get('pdf_url') or ''
        relevant=bool(re.search('EPDM|ethylene.propylene|cable joint',title,re.I) and re.search('electri|insulat|breakdown|conduct|charge|dielectr|cable|aging|ageing',title,re.I))
        if doi not in refs or pdf:refs[doi]=[doi,title,pdf,int(relevant)]
hosts={}
with (B/'题录.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['DOI','标题','开放链接','初筛']);w.writerows(refs.values())
for doi,title,u,r in refs.values():
    if r and u.startswith('https://'):hosts.setdefault(up.urlsplit(u).netloc,[]).append(u)
print(len(refs),sum(v[-1] for v in refs.values()),{h:len(v) for h,v in hosts.items()})
if __name__=='__main__' and '--fetch' in sys.argv:
    allowed=set("www.mdpi.com ietresearch.onlinelibrary.wiley.com www.researchsquare.com iopscience.iop.org ieeexplore.ieee.org jbes.journals.ekb.eg download.atlantis-press.com link.springer.com pubs.aip.org www.intechopen.com www.sciencedirect.com www.frontiersin.org doi.org nrc-publications.canada.ca www.granthaalayahpublication.org etasr.com journals.plos.org www.matec-conferences.org openaccess.city.ac.uk hal.archives-ouvertes.fr onlinelibrary.wiley.com www.nature.com iris.polito.it hal.science journals.sagepub.com www.jstage.jst.go.jp downloads.hindawi.com".split())
    with cf.ThreadPoolExecutor(6) as pool:list(pool.map(crawl,[v for h,v in hosts.items() if h in allowed]))
