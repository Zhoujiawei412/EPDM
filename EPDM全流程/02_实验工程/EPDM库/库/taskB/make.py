from pathlib import Path
import sqlite3,json
B=Path(__file__).resolve().parent
db=sqlite3.connect((B.parent/'evidenceA/batch2/materials.sqlite').as_uri()+'?mode=ro',uri=True)
db.row_factory=sqlite3.Row
rows=[dict(r) for r in db.execute("""select 编号,场景,牌号键,层级,维度,指标,名称,原值,标准值,单位,方法,测试温度,场强,配方,处理历史,来源,定位,网址,用途 from observations
where 用途='限原文组内描述' or (编号 in ('A2637','A2690')) order by 牌号键,指标,编号""")]
assert len(rows)==428
(B/'需求与证据检索.html').write_text((B/'ui.in').read_text(encoding='utf-8-sig').replace('DATA_HERE',json.dumps(rows,ensure_ascii=False).replace('</','<\\/')),encoding='utf8')

