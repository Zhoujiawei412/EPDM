"""Build the frozen D1 release. Run from taskD, never updates either database."""
import sys,sqlite3,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'taskC'))
from build import build,read,js,compile_case,search,parse,connect,closing,digest,B,C
from engine import scenes,fields,ops
from query import docs,rank
def make():
    data=build()
    data.update(version='C2 / D1',engine=digest(ROOT/'engine.js'),scenes=scenes,fields=fields,ops=ops)
    data.pop('hash')
    data['cases'].append(compile_case('原胶 · 优先非充油',search(parse('优先非充油'))))
    data['cases'].append(compile_case('原胶 · 明确零且门尼上限',search(parse('必须零充油，门尼 ML(1+4)125℃≤45'))))
    with closing(connect()) as db:
        data['diffs']=[list(r) for r in db.execute('select * from differences order by 牌号键,指标,温度')]
        data['docs']=[dict(id=i,source=s,position=p,summary=t,keywords=kw,url=db.execute('select 网址 from active where 来源=? limit 1',(s,)).fetchone()[0]) for i,(s,p,t,kw) in enumerate(docs)]
    with closing(sqlite3.connect((ROOT.parent/'data/epdm.db').as_uri()+'?mode=ro',uri=True)) as db:
        data['catalog']=[list(r) for r in db.execute('select grade_key,grade,material_class,diene_type,oil_phr from grade order by grade_key')]
    zero={data['evidence'][i]['牌号键'] for i in data['ids'] if data['evidence'][i]['指标']=='oil_phr' and float(data['evidence'][i]['标准值'])==0}
    data['crosswalk']={}
    with closing(connect()) as db:
        for g,name,c,t,o in data['catalog']:
            if t=='ENB' and o==0 and c and c!='EPM' and '充油' not in c:
                rows=list(db.execute("select 编号,核对,用途 from observations where 牌号键=? and 指标='oil_phr' order by 编号",(g,)))
                data['crosswalk'][g]='明确零充油' if g in zero else ' / '.join(' '.join(r) for r in rows) or '未找到同键记录，待核别名'
    data['hash']=hashlib.sha256(js(data).encode()).hexdigest()
    page=read(C/'page.in')
    def change(old,new):
        nonlocal page
        if old not in page:raise RuntimeError(old)
        page=page.replace(old,new)
    change('C1.evaluate','C2.evaluate')
    change('C1','D1')
    change('离线实验版','双端选型系统')
    change('EPDM 选型实验室','EPDM 智能选型')
    change('connect-src \'none\'','connect-src \'self\'')
    change('同分按样品键 UTF-16 升序排位','同分共享名次，以样品键显示次序。并列跨越前 K 边界时平分剩余席位')
    change('前 K 频率受并列规则影响','前 K 频率为共享席位折算值')
    change("'加权分','理想点分'","'加权分','缺项效用界','理想点分'")
    change('num(r.sum),num(r.ideal)',"num(r.sum),r.intervalScore&&r.u.includes(null)?r.intervalScore.map(num).join(' – '):'—',num(r.ideal)")
    change("r.rank??'—'","r.rank?(r.tied>1?'并列 '+r.rank:r.rank):'—'")
    change('破折号表示未计算。','缺项效用界按未知效用分别取 0 和 1 计算，仅供科研审查，不参与排序。破折号表示未计算。')
    change('<div class="pair"><article>',read(ROOT/'panel.in')+'<details><summary>展开直流附件证据图与原文</summary><div class="pair"><article>')
    change('<section id="controls">','</details><section id="controls">')
    change('直流附件证据与多目标选型','从工程需求到材料证据')
    change("if(r.weightsPart){", "if(r.intervalScore&&r.u.includes(null))add(n,'p','未测项的极端效用界 '+r.intervalScore.map(num).join(' 至 ')+'，不作为达标概率或排名依据');if(r.weightsPart){")
    change("+(r.source||'—'));b.onclick", "+(r.source?.startsWith('PDF-')?r.source.slice(0,8):r.source||'—'));b.title=r.key;b.onclick")
    change('/*ENGINE*/',read(ROOT/'engine.js'))
    change('/*DATA*/',js(data))
    change('</script></html>',read(ROOT/'form.js')+'</script></html>')
    change("history.push({idx,title:next.title,opts,changes})","history.push({idx,title:next.title,opts,changes,card:D.cases[idx].card})")
    (ROOT/'D1离线选型.html').write_text(page,encoding='utf8')
    (ROOT/'snapshot.json').write_text(js(data),encoding='utf8')
    print(data['hash'])
if __name__=='__main__':make()
