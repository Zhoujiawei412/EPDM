from fetch import *
urls.update({k+'2':'https://jwc.cwc.net.cn/cn/article/pdf/preview/'+urls[k].split('org/')[1]+'.pdf' for k in 'MP'})
urls['S3']='https://sumitomo-chem.com.sg/files/512E-20220701.pdf'
with cf.ThreadPoolExecutor(3) as pool:rows=list(pool.map(get,['M2','P2','S3']))
(P/'补访.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
