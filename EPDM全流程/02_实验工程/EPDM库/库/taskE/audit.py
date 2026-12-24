from reference import *
import sys
sys.path[:0]=[str(B),str(P.parent)]
import service
from taskD.parser import parse_request
from unittest.mock import patch
from collections import Counter
def audit():
    tests=[]
    def check(label,ok):
        if not ok:raise AssertionError(label)
        tests.append(label)
    hashes=load(P/'文件指纹.json')
    check('文件指纹匹配',all(sha(P.parent/k)==v for k,v in hashes.items()))
    qs=load(P/'分组需求与参考答案.json');inputs=load(P/'输入.json')
    check('题组唯一且每组两问',len({q['code'] for q in qs})==24 and all(len(q['texts'])==2 for q in qs))
    check('题组切分',Counter(q['split'] for q in qs)=={'校准':3,'测试':12,'挑战':9})
    check('冻结题面与执行输入一致',all(all(v==x[k] for k,v in q.items()) for q,x in zip(qs,inputs)))
    check('冻结规则重放',all(service.dispatch('/parse',dict(text=t,online=False))['card']==z for x in inputs for t,z in zip(x['texts'],x['parsed'])))
    check('原始值与倍率',raw==load(P/'独立证据表.json') and sum(len(r['values']) for s in raw.values() for r in s.values())==51)
    check('金标准分区',all(set(q['truth']['满足']).isdisjoint(q['truth']['违反']) and set(q['truth']['满足']+q['truth']['违反'])==set(raw[q['source']]) for q in qs if q['split']!='挑战'))
    x=load(P/'评价汇总.json')
    check('召回分母及风险分母',all(t['hit']+t['miss']==23 and t['hit']+t['bad']+t['unknown']==t['n'] for a in x['curves'].values() for t in a))
    check('风险空分母',x['mask']['整来源']['strict']['risk'] is None)
    check('配对覆盖',all(t[2]['coverage']==1 and t[2]['questions']==10 for t in x['paired'].values()))
    check('回归与首次分列',len(load(P/'修复回归.json')['rows'])==24 and x['end']['全部']['exactSet']==23)
    q='采煤机拉伸≥8MPa'
    valid=service.parse(q)
    draft={k:valid[k] for k in ['scene','grade','rules','questions']}
    with patch.object(service,'llm',return_value=json.loads(json.dumps(draft))):
        check('模拟正常模型草稿',parse_request(q,True)['status']=='在线草稿')
    for label,y in [('多余评分字段',dict(draft,score=100)),('引文无效',dict(draft,rules=[dict(draft['rules'][0],quote='虚构')]))]:
        with patch.object(service,'llm',return_value=y):
            check('模拟拒绝'+label,parse_request(q,True)['card']==valid)
    with patch.object(service,'llm',side_effect=TimeoutError()):
        check('模拟超时回退',parse_request(q,True)['card']==valid)
    check('介损无阈值不强制映射',not parse_request('介损到底是什么意思')['card']['rules'])
    check('修复后回放与期望一致',all(n['out']==sorted(q['truth']['满足']) for n,q in zip(load(P/'修复回归.json')['rows'],[q for q in qs if q['split']=='测试' for t in q['texts']])))
    save('审阅检查.json',tests);print('PASS',len(tests))
if __name__=='__main__':audit()
