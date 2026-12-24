from prepare import *
import sys,csv,re
sys.path.insert(0,str(R.parent/'research'))
import terminal as t
old=list(csv.DictReader((R/'../research/results/terminal.csv').open(encoding='utf-8-sig')))
res=[]
for row in old:
 name=row['material'];s=t.CONDUCTIVITY[name]
 peaks=[t.solve(20,s*f/t.CONDUCTIVITY['XLPE'])[0] for f in [.9,1,1.1]]
 assert abs(peaks[1]-float(row['E20']))<1e-8
 res.append(dict(name=name,sigma=s,peaks=peaks,E40=float(row['E40']),mesh=float(row['change'])))
print([(x['name'],[round(y,4) for y in x['peaks']]) for x in res])
joint=[]
for j,temp in enumerate([30,50,70]):
 for n,e,k,*_ in load('../taskF2/附件数据.json'):
    joint.append(dict(temp=temp,name=n,field=e[j],conductivity=k[j],passed=e[j]>=100 and k[j]>=.17))
assert [sum(r['passed'] for r in joint if r['temp']==temp) for temp in [30,50,70]]==[5,1,0]
h=re.sub(r'<[^>]+>',' ',(R/'terminal.html.txt').read_text(encoding='utf8'))
assert re.search(r'附件绝缘\s+EPDM\s+0.25\s+1 700\s+1 150',h)
write('附件演示.json',dict(terminal=res,joint=joint,terminalSource='https://www.mdpi.com/2073-4360/11/12/2083',jointSource='https://doi.org/10.1049/hve2.12502',context=dict(source=load('visits.json')['rows'][-1]['url'],where='表2 终端附件绝缘建模参数，不参与跨文献合并',thermal_W_mK=.25,cp_J_kgK=1700,density_kg_m3=1150)))
