s=pdf('d0759')
assert '10.21203/rs.3.rs-10931593/v1' in s and '4640' in s
url='https://doi.org/10.21203/rs.3.rs-10931593/v1'
version='Research Square v1 2026-10-12 预印本'
grade='DOW|NORDELIP4640'
missing=[]
for i,(name,code,unit,measure) in enumerate([
('正直流击穿场强','dc_pos','kV/mm','+DC 2.5 kV/s'),
('负直流击穿场强','dc_neg','kV/mm','-DC 2.5 kV/s'),
('交流击穿场强','ac60','kV/mm','AC 60Hz 1 kV/s'),
('拉伸强度','tensile','MPa','10 mm/min 50%RH'),
('断裂伸长率','elong','%','10 mm/min 50%RH')]):
    for t in [(1,3,5,7,8)[i],(2,4,6,9,10)[i]]:
        fitted=t in (2,4,6,9,10)
        section=re.split(r'(?m)^\s*Table '+str(t)+r'\s+',s)[-1]
        rows2=[l.split() for l in section.splitlines() if re.match(r'^\s*(0|5|10|20|30)\s+\d',l)][:5]
        assert [x[0] for x in rows2]==['0','5','10','20','30'],(t,rows2)
        for fill,*vals in rows2:
            assert len(vals)==(3 if fitted else 12 if i<3 else 9),(t,vals)
            for j,v in enumerate(vals):
                tag=['形状参数','尺度参数','B10'][j] if fitted else '试样'+str(j+1)
                if v in ('-','–','—'):
                    missing.append(dict(表号=t,填料phr=fill,列=tag,原值=v,处理='缺失不插补'))
                    continue
                assert float(v)>0
                k=code+(['_shape','_scale','_b10'][j] if fitted else '_raw')
                labels[k]=(name+(tag if fitted else '实测'),'1' if fitted and j==0 else unit,'电学' if i<3 else '力学')
                recipe=f'4640 100g 改性微米SiC 25g 改性纳米hBN {fill}g ZnO 6g 硬脂酸13g DCP1.7g 硫0.3g'
                add(grade,k,v,measure+(' 1mm 油浴 球电极' if i<3 else '')+(' Weibull' if fitted else ''),'25℃' if i<3 else '23℃',recipe,'120℃ 1h、80℃ 30min，200℃ 4MPa 压制',f'表{t} hBN {fill} phr '+tag,'预印本拟合仅对照' if fitted else '预印本实测待复核','材料与制备节，限同组科研使用，不推断接头性能')
                items[-1].update(场景='高压绝缘复合试片',方案=tag,核对='预印本表格解析')
export('试片缺失值',missing)
