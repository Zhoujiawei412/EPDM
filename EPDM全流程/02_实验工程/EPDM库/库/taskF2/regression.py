from language_check import *
# Post-hoc diagnostics only. Do not use in live selection.
def flag(t):
 return bool(re.search('还没定|单位我忘了|上限还是下限',t))
def normalize(t):
 return re.sub(r'(?<=\d)\s*或以下(?=[，。]|$)','及以下',t)
data=read('新题逐项.json')
assert [x['id'] for x in data if flag(x['text'])]==['F09','F15','F17']
assert [x['id'] for x in data if normalize(x['text'])!=x['text']]==['F12']
x=data[11]
assert x['id']=='F12' and len(x['sets'][0])==2 and not any(x['setOK'])
trial=l.run([dict(card=parse(x['answers'][0],normalize(x['text']))),dict(card=parse(x['answers'][0],normalize('介损低于0.1或拉伸超过10 MPa')))])
assert trial[0]['out']==x['sets'][0] and trial[1].get('error')
assert all(x['answers'][:2]==['ASK','ASK'] for x in data if x['expected']=='ASK')
save('事后验证.json',dict(triggered=[x['id'] for x in data if flag(x['text'])],F12=trial,scope='同批题事后回归，不进入主结果'))
print('Regression PASS')
