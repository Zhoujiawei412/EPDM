import csv,os,sys
from pathlib import Path
p=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(p/'.mpl'))
sys.path.insert(0,str(p.parent.parent/'EPDM库/库/taskF5/.deps'))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'font.sans-serif':['Microsoft YaHei','SimHei','Noto Sans CJK SC'],'pdf.fonttype':42,'font.size':12})
rows=list(csv.DictReader((p/'grade_holdout.csv').open(encoding='utf-8-sig')))
fig,ax=plt.subplots(figsize=(8,4.1))
ax.axvline(9,color='#566e7e',linestyle='--');ax.axhline(16,color='#566e7e',linestyle='--')
for name,col,marker in [('其余试片','#1e7096','o'),('3112PM','#be5c20','^'),('2032PM','#017465','D')]:
 a=[(float(r['actual_s']),float(r['actual_logrho'])) for r in rows if (r['grade'] if r['grade'] in ['3112PM','2032PM'] else '其余试片')==name]
 ax.scatter(*zip(*a),s=68,label=name,c=col,marker=marker,zorder=3)
assert len(rows)==9 and [r['grade'] for r in rows if float(r['actual_s'])>=9 and float(r['actual_logrho'])>=16]==['2032PM']
ax.set(xlabel='拉伸强度（MPa）',ylabel='体积电阻率的常用对数（以 Ω·cm 计）',ylim=(14.3,16.65),xlim=(6,14))
ax.legend(loc='lower right',frameon=False);ax.spines[['right','top']].set_visible(False);fig.tight_layout()
for ext in ['pdf','png']:fig.savefig(p/'figures'/('采煤机电缆九种试片的双指标筛选.'+ext),dpi=300)
