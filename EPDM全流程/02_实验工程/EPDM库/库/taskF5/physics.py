from core import *
import terminal as t,numpy as np
def run():
 a=read('../taskF4/附件演示.json')
 records=[];errors=[]
 for n in [5,10,20,30,40]:
    _,v,field,xy=t.solve(n,1,True)
    r=np.r_[np.linspace(21,37,n+1),np.linspace(37,105,n+1)[1:]]
    analytic=200*np.log(105/r)/np.log(5)
    radial=200/(xy[:,0]*np.log(5))
    errors.append(dict(n=n,triangles=len(field),max_abs_kV=float(max(abs(v-analytic))),field_RMS_percent=float(np.sqrt(np.mean(((field-radial)/radial)**2))*100)))
    for x in a['terminal']:
        peak=t.solve(n,x['sigma']/t.CONDUCTIVITY['XLPE'])[0]
        if n==20:assert abs(peak-x['peaks'][1])<1e-8
        if n==40:assert abs(peak-x['E40'])<1e-8
        records.append(dict(n=n,material=x['name'],sigma_S_m=x['sigma'],peak_kV_mm=peak))
 assert np.all(np.diff([x['max_abs_kV'] for x in errors])<0)
 csvout('有限元复算.csv',records);csvout('解析解校验.csv',errors)
 print(errors)
 rows=csvin('../taskF2/接头证据增补.csv')
 for x in a['joint']:
    z=[v for v in rows if v['配方方案']==x['name'] and v['试验温度 ℃']==str(x['temp'])]
    assert len(z)==2
    for v in z:assert float(v['图中标注值'])==x['field' if v['单位']=='kV/mm' else 'conductivity']
 write('附件.json',a)
if __name__=='__main__':run()
