s=pdf('26868')
assert '4725P' in s and all(v in s for v in ('166.84','56.85','35.06','2.25 kV'))
source='L25';url='https://www.mdpi.com/2073-4360/17/18/2523';version='2025 Polymers 17 2523';extract='公开PDF表1–2和正文逐项核读'
labels.update(tm=('熔融峰温度','℃','热学'),tc_peak=('结晶峰温度','℃','热学'),texo=('交联放热峰温度','℃','加工'),delta_h=('交联反应焓变','J/g','加工'),delta_v=('界面击穿电压增量','kV','电学'))
for j,recipe in enumerate(['未改性对照','0.5 phr AOHBP 2 phr DCP']):
    for k,values in [('tm',['38.26','38.57']),('tc_peak',['22.53','22.75']),('texo',['180.13','182.25']),('delta_h',['11.82','17.37'])]:
        first=k in ('tm','tc_peak')
        assert values[j] in s
        add(g,k,values[j],'DSC' if first else 'DSC 氮气 10℃/min','' if first else '30–220℃',recipe,'§2.1及图7制样' if first else '交联反应过程','表1' if first else '表2')
        items[-1]['场景']='直流附件试片'
    for pressure,v in ([('0','166.84'),('0.6','56.85')] if not j else [('0.6','35.06')]):
        add(g,'breakdown',v,f'DC 0.3 kV/s，压力{pressure} MPa，Weibull','',recipe,'§2.1、§2.5','§3.4 图12正文',note='压力相关体击穿，非界面值；温度待核')
        items[-1].update(场景='直流附件试片',层级='交联试片',方案=pressure+' MPa')
add(g,'delta_v','2.25','DC 0.3 kV/s，压力0.3 MPa','','AOHBP/EPDM-XLPE 相对 EPDM-XLPE','§2.1、§2.6','图13正文',note='差值，不作为任一界面的绝对值或场强')
items[-1].update(场景='直流附件界面',层级='界面')
