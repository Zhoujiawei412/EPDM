"""从冻结的文献表及本地牌号库生成研究页和逐行复核文件。"""
import csv
import json
import math
import re
import sqlite3
from pathlib import Path

import numpy as np
from . import models, terminal
from epdm.search import search

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results'
MINE = '采煤机绝缘'
DOW = 'Dow参考配方'
PUMP = '潜油泵绝缘'
MINE_URL = 'https://doi.org/10.16105/j.dxdl.1672-6901.202306004'
PUMP_URL = 'https://doi.org/10.16105/j.dxdl.1672-6901.202306005'


def paper(file, study, exponent, url):
    rows = []
    with (ROOT / file).open(encoding='utf-8-sig') as f:
        for raw in csv.DictReader(f):
            r = {k: float(v) if v else None for k,v in raw.items()
                 if k in ('strength','mooney','enb','elongation','tear')}
            r.update(study=study, grade=raw['grade'], alias=raw['alias'], url=url,
                     location='表2', x_source=raw.get('x_source','同文表2'),
                     logrho=exponent + math.log10(float(raw[f'resistivity_1e{exponent}'])))
            rows.append(r)
    return rows


def identity(g):
    name = re.sub(r'[^A-Z0-9]', '', g['grade'].upper())
    if 'MITSUI' in g['supplier'].upper():
        return 'MITSUI' + name.removeprefix('MITSUIEPT')
    if name.startswith('NORDEL'):
        return 'DOW' + name.removeprefix('NORDEL').removeprefix('IP')
    if name.startswith('KEP') or name == 'X3012P':
        return name
    return g['supplier'].upper()+'|'+name


def read_db():
    path = ROOT.parent / 'data' / 'epdm.db'
    db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        grades = [dict(r) for r in db.execute('SELECT * FROM grade ORDER BY grade_key')]
        obs = db.execute("""SELECT g.*, o.value_num, o.page_ref, s.url FROM observation o
            JOIN grade g USING (grade_key) JOIN source s ON s.id=o.source_id
            WHERE o.field=? AND g.mooney_temp=125 AND g.mooney_ml='1+4'
            AND g.diene_type='ENB' AND s.url LIKE '%dow.com/%nordel-epdm-product-selection-guide%'
            ORDER BY g.grade_key""", ('配方试片 · 室温拉伸强度（MPa）',))
        dow = [dict(grade=r['grade'],alias=identity(r),mooney=r['mooney_value'],
                    enb=r['diene_wt'],strength=r['value_num'],logrho=None,study=DOW,
                    url=r['url'],location=r['page_ref'],x_source='库中同牌号原胶主记录')
               for r in obs if None not in (r['value_num'],r['mooney_value'],r['diene_wt'])]
        sources = {k:u for k,u in db.execute("""SELECT o.grade_key,group_concat(DISTINCT s.url)
                    FROM observation o JOIN source s ON s.id=o.source_id
                    JOIN grade g ON o.grade_key=g.grade_key
                    WHERE ((o.field='diene_wt' AND abs(o.value_num-g.diene_wt)<0.000001)
                    OR (o.field='mooney_value' AND abs(o.value_num-g.mooney_value)<0.000001))
                    AND s.url LIKE 'https://%'
                    GROUP BY o.grade_key HAVING COUNT(DISTINCT o.field)=2""")}
        return grades, dow, sources
    finally:
        db.close()


def margin(s, rho, strength=9, log_threshold=16):
    return min(math.log10(max(s,1e-12)/strength),rho-log_threshold)


def holdout(rows, test):
    excluded = {r['alias'] for r in test}
    return [r for r in rows if r['alias'] not in excluded]


def predictions(train, test):
    return {k: models.predict(train,test,k,hierarchical=k=='strength')
            for k in ('strength','logrho')}


def search_control(item, target):
    """用原检索器原函数处理文献行；各行只有实测的两个可比输入。"""
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    try:
        db.execute('CREATE TABLE grade(grade_key TEXT, mooney_value REAL, mooney_ml TEXT, mooney_temp REAL, diene_wt REAL)')
        db.execute('INSERT INTO grade VALUES (?,?,?,?,?)',
                   (item['alias'], item['mooney'], '1+4', 125, item['enb']))
        return search(db, target_mooney=target[0], target_diene=target[1], top=1)[0]['score']
    finally:
        db.close()


def backtest(train, mine):
    folds = []
    for item in mine:
        fit = holdout(train,[item])
        local = [r for r in fit if r['study']==MINE]
        passed = [r for r in local if margin(r['strength'],r['logrho'])>=0]
        ref = models.features(passed or local).mean(axis=0)
        scale = models.features(local).std(axis=0)
        delta = (models.features([item])[0]-ref)/np.where(scale==0,1,scale)
        bayes = predictions(fit,[item])
        s,r = [models.ridge(fit,[item],k)[0] for k in ('strength','logrho')]
        bs,br = bayes['strength'][0],bayes['logrho'][0]
        folds.append(dict(grade=item['grade'], passed=int(margin(item['strength'],item['logrho'])>=0),
                          rule=-float(np.linalg.norm(delta)),search_ui=search_control(item,ref),ridge=margin(s,r),
                          bayes=margin(bs[0],br[0]),actual_s=item['strength'],actual_logrho=item['logrho'],
                          ridge_s=s,ridge_logrho=r,bayes_s=bs[0],bayes_logrho=br[0],
                          s_lo=bs[1],s_hi=bs[2],rho_lo=br[1],rho_hi=br[2],ntrain=len(fit)))
    return folds


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def hull(points):
    points = sorted(set(points))
    def half(seq):
        line=[]
        for p in seq:
            while len(line)>=2 and cross(line[-2],line[-1],p)<=0:
                line.pop()
            line.append(p)
        return line[:-1]
    return half(points)+half(points[::-1])


def candidates(grades, obs, sources):
    boundary=hull([(r['mooney'],r['enb']) for r in obs if r['study']==MINE])
    seen={r['alias'] for r in obs}
    audit=[]; accepted=[]
    for g in grades:
        key=identity(g)
        x=(g['mooney_value'],g['diene_wt'])
        if key in seen:
            reason='已有文献观测或同牌号'
        elif g['material_class']!='EPDM' or g['diene_type']!='ENB' or g['form']=='液体' or (g['oil_phr'] or 0)>0:
            reason='材料类别、二烯或充油状态不适用'
        elif None in x or g['mooney_temp']!=125 or g['mooney_ml']!='1+4':
            reason='原胶数值或门尼条件不匹配'
        elif not sources.get(g['grade_key']):
            reason='未配齐两项原胶指标的公开网页出处'
        elif any(k in (g['conflict'] or '') for k in ('mooney','diene','oil_phr','material_class')):
            reason='模型输入存在来源冲突'
        elif not all(cross(a,b,x)>=-1e-9 for a,b in zip(boundary,boundary[1:]+boundary[:1])):
            reason='超出采煤机原胶二维凸包'
        else:
            reason='可估计';seen.add(key)
            accepted.append(dict(grade=g['grade'],supplier=g['supplier'],alias=key,study=MINE,
                                 mooney=x[0],enb=x[1],key=g['grade_key'],
                                 form=g['form'] or '未披露',oil=g['oil_phr'],sources=sources.get(g['grade_key'],'')))
        audit.append(dict(grade_key=g['grade_key'],grade=g['grade'],reason=reason))
    return accepted,audit


def export(name,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with (OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fields)
        w.writeheader();w.writerows(rows)


def transfer(training,test_study):
    comparable=[r for r in test_study if None not in (r['mooney'],r['enb'])]
    fit=holdout(training,comparable)
    result=[]
    for k in ('strength','logrho'):
        if not any(r.get(k) is not None for r in fit):
            continue
        tests=[r for r in comparable if r.get(k) is not None]
        if not tests: continue
        pred=models.predict(fit,tests,k,hierarchical=k=='strength')
        simple=models.ridge(fit,tests,k)
        for t,(m,lo,hi),s in zip(tests,pred,simple):
            result.append(dict(study=t['study'],grade=t['grade'],target=k,actual=t[k],
                               ridge=s,mean=m,lo=lo,hi=hi,ntrain=sum(r.get(k) is not None for r in fit)))
    return result


def main():
    OUT.mkdir(exist_ok=True)
    grades,dow,sources=read_db()
    mine=paper('mine.csv',MINE,14,MINE_URL)
    pump=paper('pump.csv',PUMP,15,PUMP_URL)
    train=mine+dow
    obs=train+pump
    folds=backtest(train,mine)
    ext=transfer(train,pump)+transfer(mine,dow)+transfer(dow,mine)
    cand,audit=candidates(grades,obs,sources)
    if cand:
        post=predictions(train,cand)
        for r,s,p in zip(cand,post['strength'],post['logrho']):
            r.update(strength=s[0],s_lo=s[1],s_hi=s[2],logrho=p[0],rho_lo=p[1],rho_hi=p[2],
                     margin=margin(s[0],p[0]))
        cand.sort(key=lambda r:(-r['margin'],r['grade'],r['key']))
    fem=terminal.results()
    export('observations.csv',obs);export('coverage.csv',audit);export('predictions.csv',cand)
    export('grade_holdout.csv',folds);export('study_holdout.csv',ext)
    export('terminal.csv',[dict(material=r['material'],conductivity=r['conductivity'],
           E10=r['mesh'][0],E20=r['mesh'][1],E40=r['mesh'][2],published=r['published'],
           change=r['relative_change']) for r in fem])
    pack=dict(obs=obs,folds=folds,external=ext,candidates=cand,fem=fem,total=len(grades))
    content=(ROOT/'report.template.html').read_text(encoding='utf8').replace(
        '__RESEARCH_DATA__',json.dumps(pack,ensure_ascii=False,allow_nan=False).replace('<',r'\u003c'))
    (ROOT.parent/'epdm/assets/research.html').write_text(content,encoding='utf8')
    print(f'{len(grades)} 条主记录，{len(obs)} 组观测，{len(cand)} 条库内待验证候选，{len(folds)} 个牌号回测。')


if __name__=='__main__':
    main()

