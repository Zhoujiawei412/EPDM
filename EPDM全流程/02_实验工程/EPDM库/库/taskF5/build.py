from core import *
def build():
 page=(P/'page.html').read_text(encoding='utf-8-sig')
 for k,name in [('ENGINE','engine.js'),('COMPILE','compiler.cjs')]:page=page.replace(k,(P.parent/'taskD'/name).read_text(encoding='utf-8-sig').replace('module.exports=(D,input)','(D,input)'))
 qs=[]
 for x in read('../taskF4/逐题.json'):
    a,b=[x['methods'][j] for j in [2,3]]
    qs.append(dict(id=x['id'],text=x['text'],local=a['card'],model=b['card'],a=a['reason'],b=b['reason'],same=x['route']=='待确认'))
 bundle=[read('../taskD/D2快照.json'),read('附件.json'),qs]
 (P/'F5智能选型.html').write_text(page.replace('BUNDLE',json.dumps(bundle,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
if __name__=='__main__':build()
