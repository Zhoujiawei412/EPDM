s=' '.join(pdf('2edec').split())
assert '3760P' in s
source='OX23';version='Polymers 2023 15 2329';url='https://doi.org/10.3390/polym15102329';extract='公开表1、2、4及实验段核读'
labels.update(mh=('最大转矩','N·m','加工'),ml_torque=('最小转矩','N·m','加工'),t10=('硫化T10','min','加工'),t90=('硫化T90','min','加工'),water_angle=('热氧老化序列水接触角','°','长期可靠性'))
for j,angles in enumerate(['104.0 105.5 97.0 95.5 93.5 91.5','108.0 108.1 107.5 105.1 102.6 94.8']):
    recipe='EPDM100 N330 100 硫1.5 TMTD1.5 ZnO5 SA1 KN4006 70 phr '+['#1 无防老剂','#2 RD1 4010-NA 2'][j]
    for k,v in zip(['mh','ml_torque','t10','t90'],['20.29 2.09 1.46 12.23','18.55 2.25 0.98 11.32'][j].split()):
        assert v in s
        add('DOW|NORDELIP3760P',k,v,'GB/T 16584–1996 GT-M2000-A 约5g','170℃',recipe,'硫化仪30min','表1–2 §2.3.1')
        items[-1]['场景']='热氧老化研究'
    for hour,v in zip([0,24,72,120,168,336],angles.split()):
        assert v in s
        add('DOW|NORDELIP3760P','water_angle',v,'JC2000D2 蒸馏水 50%RH','15℃',recipe,f'ISO188:2011 空气120±2℃ {hour}h','表1、4 §2.2.2、2.3.4',note='表面润湿性，非绝缘寿命')
        items[-1]['场景']='热氧老化研究'
