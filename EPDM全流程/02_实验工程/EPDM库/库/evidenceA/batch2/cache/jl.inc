s=pdf('78089')
assert 'Jilin Chemical' in s and '4045' in s
source='JL22';version='Polymers 2022 14 1205';url='https://www.mdpi.com/2073-4360/14/6/1205';extract='PDF制样段及期刊网页表1–3核读'
labels.update(m100=('100%定伸应力','MPa','力学'),tga5=('失重5%温度','℃','热学'),tmax=('最大失重速率温度','℃','热学'),residue=('残余质量分数','%','热学'))
def jilin(fill,k,v,aged=False):
    thermal=k in ('tga5','tmax','residue')
    method='STA449 F5 氮气 20℃/min' if thermal else 'ASTM D2240' if k=='hardness' else 'ASTM D412 500 mm/min'
    recipe=f'C{fill} EPDM100 SiO2 {40-fill} CNT {fill} ZnO8 MgO4 4010NA 2 TAIC2 DCP4.5 phr'
    add('JILIN CHEMICAL|4045',k,v,method,'室温至600℃' if thermal else '' if k=='hardness' else '室温',recipe,'160℃ 15MPa MDR最佳时间'+(' 热氧老化150℃ 168h' if aged else ' 未老化'),'§2 表1、'+('表3' if thermal else '表2'),note='未擅自合并为J4045，±含义按原文保留')
    items[-1].update(场景='吉林4045复合试片',标准值=v.split(' ± ')[0])
for k,series in [('hardness','66 71 72 74 75'),('m100','1.7 2.5 3.4 4.8 6.5'),('elongation','863 748 568 382 328'),('strength','19.8 19.9 18.3 16.0 16.5')]:
    for fill,v in zip([0,2,4,8,10],series.split()):jilin(fill,k,v)
for fill,aged,series in [(0,False,'430.8±1.2 488.5±0.2 33.6±0.2'),(0,True,'442.7±1.1 486.0±0.3 34.3±0.3'),(10,False,'434.6±0.9 488.3±0.3 34.1±0.2'),(10,True,'447.6±1.0 489.6±0.4 34.5±0.1')]:
    for k,v in zip(['tga5','tmax','residue'],series.split()):jilin(fill,k,v.replace('±',' ± '),aged)
