from prepare import *
page=(R/'page.html').read_text(encoding='utf-8-sig')
bundle=[load(n) for n in ['语言.json','动态策略.json','附件演示.json','确认草稿.json','../taskD/D2快照.json']]
for k,name in [('ENGINE','engine.js'),('COMPILE','compiler.cjs')]:page=page.replace(k,(R.parent/'taskD'/name).read_text(encoding='utf-8-sig').replace('module.exports=(D,input)','(D,input)'))
(R/'F4研究看板.html').write_text(page.replace('BUNDLE',json.dumps(bundle,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')
