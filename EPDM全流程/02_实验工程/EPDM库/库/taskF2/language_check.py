from questions import *
import sys,re,hashlib
sys.path.insert(0,str(P.parent/'taskF'))
import language as l
import replicate
def read(k):return json.loads((P/k).read_text(encoding='utf-8-sig'))
def parse(a,t):
 if a=='ASK':return None
 tokens=a.split()
 if len(tokens)<2:raise ValueError(a)
 rules=[]
 for tok in tokens[1:]:
    z=re.fullmatch(r'([SLRT])\[(.+),(.+)\](MPa|%)',tok)
    if z:rules.append([z[1],'区间',z[2],z[4],z[3]])
    else:
        z=re.fullmatch(r'([SRLT])(>=|<=|>|<)([0-9.e+-]+)(MPa|kPa|Ω·cm|Ω·m|%)?',tok)
        rules.append([*z.groups()[:3],z[4] or '1'])
 return l.card(tokens[0],rules,t)
def key(c):return l.sig(c) if c else 'ASK'
def score():
 assert hashlib.sha256((P/'新题预设.json').read_bytes()).hexdigest().upper()=='A1F76E9E3F55B9A2786570F4D6F1A0656F59D6259A178C5EFE0D3B7ED4BF5AB5'
 for i in range(6):
    q=read(f'Q{i}.json');a=read(f'A{i}.json')
    assert sorted(x['id'] for x in (q if i<3 else q['tasks']))==sorted(x['id'] for x in a)
 ab=sum([read(f'A{i}.json') for i in range(3)],[])
 save('原84作答.json',ab)
 old=replicate.score(ab)
 assert len(ab)==84
 keys={q['id']:q['answer'] for q in read('新题预设.json')}
 tasks=read('Q4.json')['tasks']
 tests=[];raw=[];blocks=[]
 for q in sorted(tasks,key=lambda q:q['id']):
    i=q['id'];t=q['text'];gold=parse(keys[i],'')
    a=[next(x['answer'] for x in read(f'A{n}.json') if x['id']==i) for n in range(3,6)]
    s=t
    for k,v in q['terms'].items():s=s.replace(k,v)
    cards=[l.parse_request(z)['card'] for z in (t,s)]+[parse(v,t) for v in a]
    tests.append(dict(id=i,text=t,expected=keys[i],answers=a,ok=[key(c)==key(gold) for c in cards],cards=cards[:2]))
    raw+=[dict(card=c or l.card('M',[])) for c in [gold]+cards]
 results=l.run(raw)
 for j,r in enumerate(tests):
    vals=results[6*j:6*(j+1)]
    r['sets']=[v['out'] for v in vals]
    r['errors']=[v.get('error','') for v in vals]
    if r['expected']=='ASK':
        r['ok'][:2]=[bool(v.get('error')) for v in vals[1:3]]
    else:
        assert not vals[0].get('error')
        r['setOK']=[not v.get('error') and v['out']==vals[0]['out'] for v in vals[1:]]
 methods=['D2','词表+D2','直接 GPT','词表+GPT','独立核对']
 for j,m in enumerate(methods):
    valid=[x for x in tests if x['expected']!='ASK'];ask=[x for x in tests if x['expected']=='ASK']
    blocks.append(dict(method=m,numeric=sum(v['ok'][j] for v in valid),ask=sum(v['ok'][j] for v in ask),noDispute=sum(v['ok'][j] for v in tests if v['id']!='F04'),sets=sum(v['setOK'][j] for v in valid),outputsOnAsk=sum(bool(v['sets'][j+1]) for v in ask)))
 save('新题逐项.json',tests);save('模型核验.json',dict(old=old,new=blocks))
 print(old,blocks)
if __name__=='__main__':score()

