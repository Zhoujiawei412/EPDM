s=pdf('3a274')
assert '17.5' in s and '2.66' in s and 'MV/mm' in s
source='L';url='https://www.mdpi.com/2073-4360/14/21/4625';version='2022';extract='PDF表4核读'
labels.update(eth_raw=('阈值场强（原表单位存疑）','MV/mm','电学'),beta1=('低场区斜率','1','电学'),beta2=('高场区斜率','1','电学'))
for temp,values in zip([30,40,50,70],['17.5 1.01 2.66','16.5 1.11 2.62','13.8 1.12 2.41','9.5 1.05 2.15']):
    assert values in ' '.join(s.split())
    for k,v in zip(['eth_raw','beta1','beta2'],values.split()):
        add('DuPont|4725P',k,v,'J-E 双对数拟合，逐点40min',f'{temp}℃','EPDM-g-GMO，0.5 phr GMO，2 phr DCP','§2','表4、图6','单位待核' if k=='eth_raw' else '限原文组内描述','表头MV/mm与测试范围kV/mm不一致，禁止自动换算')
        items[-1].update(场景='直流终端',层级='交联试片',场强='5–45 kV/mm')
        if k=='eth_raw':items[-1]['标准值']=''
