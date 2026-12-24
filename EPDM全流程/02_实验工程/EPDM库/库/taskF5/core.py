import sys,json,hashlib,csv,os
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path[:0]=[str(P/'.deps'),str(P.parent/'research')]
os.environ['MPLCONFIGDIR']=str(P/'.mpl')
def read(n):return json.loads((P/n).read_text(encoding='utf-8-sig'))
def write(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
def csvout(n,rows):
 with (P/n).open('w',encoding='utf-8-sig',newline='') as h:
    w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def csvin(n):
 with (P/n).open(encoding='utf-8-sig') as h:return list(csv.DictReader(h))
