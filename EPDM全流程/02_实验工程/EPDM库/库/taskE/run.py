from reference import *
import sys,sqlite3,subprocess,platform,time,os,urllib.request as http,collections,statistics,math
sys.path[:0]=[str(B),str(B.parent)]
from query import search,parse,rank
from epdm.search import search as original
from contextlib import closing
def stats(v):
 return dict(n=len(v),median=statistics.median(v),P95=sorted(v)[math.ceil(len(v)*.95)-1],qps=1000*len(v)/sum(v))
qs=load(P/'分组需求与参考答案.json')
evidence=load(P/'独立证据表.json')
env={k:v for k,v in os.environ.items() if k not in ['EPDM_API_KEY','OPENAI_API_KEY']}
start=time.perf_counter()
proc=subprocess.Popen([sys.executable,str(P/'baseline.py'),'--port','0'],cwd=B.parent,env=env,stdout=subprocess.PIPE)
try:
 url=proc.stdout.readline().decode('utf8').strip().split()[-1].split('/manage')[0]
 startup=(time.perf_counter()-start)*1000
 def api(text):
    b=json.dumps(dict(text=text,online=False)).encode()
    req=http.Request(url+'/api/selection/parse',b,{'Origin':url,'Content-Type':'application/json'})
    with http.urlopen(req,timeout=5) as f:return json.load(f)['card']
 t=time.perf_counter();api(qs[0]['texts'][0]);cold=1000*(time.perf_counter()-t)
 elapsed=[]
 for q in qs:
    q['parsed']=[]
    for text in q['texts']:
        t=time.perf_counter();q['parsed'].append(api(text));elapsed.append((time.perf_counter()-t)*1000)
    if q['split']!='挑战':q['b3']=search(q['card'])['handoff']['joint']
finally:
 proc.terminate();proc.wait()
save('输入.json',qs)
subprocess.run(['node','bench.cjs'],cwd=P,check=True)
execution=load(P/'执行.json')
lat=execution['perf']
lat.update(nodeWarm=stats(lat['latency']),httpWarm=stats(elapsed),http_ms=elapsed,python=sys.version,os=platform.platform(),serverStart=startup,httpFirst=cold,failures=0)
save('性能.json',lat)
with closing(sqlite3.connect((B.parent/'data/epdm.db').as_uri()+'?mode=ro',uri=True)) as db:
 db.row_factory=sqlite3.Row
 legacy=[x['grade']['grade_key'] for x in original(db,diene_type='ENB',oil_zero=True,exclude_epm=True,top=999)]
save('旧检索对照.json',{'明确零充油且ENB排除EPM':legacy,'A2明确零':next(q for q in qs if q['code']=='X5')['truth']['满足']})
print('http',stats(elapsed),'node',lat['nodeWarm'],'legacy',len(legacy))

