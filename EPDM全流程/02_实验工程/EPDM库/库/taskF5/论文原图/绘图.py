"""从同名 CSV 直接绘图。依赖 Python、Matplotlib、NumPy 和中文字体。"""
from pathlib import Path
import sys,os,hashlib,csv,json
P=Path(__file__).resolve().parent
if (P.parent/'.deps').exists():
 sys.path.insert(0,str(P.parent/'.deps'))
 os.environ['MPLCONFIGDIR']=str(P.parent/'.mpl')
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt,font_manager as fm,tri as mtri
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
f=Path(os.environ.get('EPDM_FONT','C:/Windows/Fonts/msyh.ttc'))
if f.exists():
 fm.fontManager.addfont(f);font=fm.FontProperties(fname=f).get_name()
else:
 font=next((n for n in ['Noto Sans CJK SC','Source Han Sans CN','PingFang SC','Microsoft YaHei','SimHei'] if n in fm.get_font_names()),None)
 if not font:raise RuntimeError('请用 EPDM_FONT 指定中文字体文件')
mpl.rcParams.update({'font.family':font,'font.size':12,'axes.labelsize':13,'axes.unicode_minus':False,'axes.axisbelow':True,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.9,'axes.edgecolor':'#334354','xtick.direction':'out','ytick.direction':'out','text.color':'#15283b','axes.labelcolor':'#15283b','xtick.color':'#15283b','ytick.color':'#15283b','legend.frameon':False,'pdf.fonttype':42,'svg.fonttype':'path','savefig.bbox':'tight','savefig.pad_inches':.12})
colors=['#14639a','#cf5c19','#008477','#8652a1','#89671b','#bb4573','#324049']
idx=json.loads((P/'索引.json').read_text(encoding='utf8'))
for ext in ['PNG','PDF','SVG']:(P/ext).mkdir(exist_ok=True)
def bars(k,rows,cols):
 n=len(rows);m=len(cols)-1
 y=np.arange(n);stack=k=='D01'
 fig,ax=plt.subplots(figsize=(8.6,max(3.6,1.35+n*(.42 if stack or m==1 else .54 if m==2 else .7))))
 left=np.zeros(n)
 for j,name in enumerate(cols[1:]):
    a=np.array([float(t[name]) for t in rows])
    if stack:
        ax.barh(y[a>0],a[a>0],.68,left=left[a>0],color=['#087f76','#acbacc','#cb6125'][j],label=name)
        left+=a
    else:
        h=.76/m
        ax.barh(y[a>0]+(j-(m-1)/2)*h,a[a>0],h*.9,color=colors[j],label=name)
 labs=[r[cols[0]] for r in rows]
 if k=='V01':labs=[v.split()[0] for v in labs]
 if k=='C01':labs=['KEP 510' if v=='510' else v for v in labs]
 ax.set_yticks(y,labs);ax.invert_yaxis();ax.set_ylim(n-.45,-.55)
 ax.grid(axis='x',color='#dfe5ea',lw=.6);ax.tick_params(axis='y',length=0,pad=7)
 ax.spines['left'].set_visible(False)
 units={'A01':'观测记录数（条）','B01':'查询数（条）','C01':'进入前三名的频率（%）','D01':'候选记录数（条）','E01':'问题与候选组合数（个）','F01':'条件全部正确的问句数（句）','F04':'召回率（%）','F10':'相对随机策略的召回率差（百分点）','F13':'文献组合改变次数（次）','T03':'局部峰值场强（kV/mm）','J02':'直流特征击穿场强（kV/mm）','J03':'导热率［W/(m·K)］','V01':'联合通过题数（题）','V02':'通过题数（题）'}
 if k in ['F06','F08','F09']:units[k]='比例（%）'
 ax.set_xlabel(units.get(k,'题数（题）'),labelpad=7)
 if k in ['F04','F06','F08','F09','C01']:ax.set_xlim(0,100)
 elif k not in ['T03','J02','J03','F10']:ax.xaxis.set_major_locator(mpl.ticker.MaxNLocator(nbins=7,integer=True))
 if m>1:ax.legend(loc='lower center',bbox_to_anchor=(.5,1.005),ncol=m,fontsize=11)
 return fig
def curves(k,rows,cols):
 fig,ax=plt.subplots(figsize=(8.1,4.65))
 x=[float(r[cols[0]]) for r in rows]
 for i,k2 in enumerate(cols[1:]):
    label,unit=k2.split(' ',1)
    ax.plot(x,[float(r[k2]) for r in rows],color=colors[i],marker='os^DX'[i],ms=6,ls=['-','--','-.',':','--'][i],lw=1.85,label=label,markerfacecolor='white',markeredgewidth=1.4)
 ax.set_xticks(x);ax.set_xlabel(cols[0]);ax.set_ylabel(unit);ax.grid(axis='y',lw=.6,color='#dce4e8')
 if k!='T01':ax.set_ylim(0,103);ax.set_yticks(range(0,101,20))
 ax.legend(ncol=2 if k=='T01' else 3 if len(cols)>4 else len(cols)-1,loc='lower center',bbox_to_anchor=(.5,1.01),fontsize=10.8)
 return fig
def errors(rows):
 fig,axes=plt.subplots(1,2,figsize=(10,4),gridspec_kw={'wspace':.34})
 for j,(name,label) in enumerate([('max_abs_kV','最大电势绝对误差（kV）'),('field_RMS_percent','场强相对均方根误差（%）')]):
    x=[int(r['n']) for r in rows];a=axes[j]
    a.plot(x,[float(r[name]) for r in rows],marker='os'[j],lw=2,color=colors[j]);a.set_ylim(bottom=0);a.set_xticks(x)
    a.set_xlabel('网格参数 n');a.set_ylabel(label);a.grid(axis='y',lw=.6,color='#dce4e8')
 return fig
def field(rows):
 # 重建原求解器的三角网格，并用单元中心坐标核对编号。
 n=20;z=np.linspace(0,200,4*n+1)
 cap=45+60*(1-np.cos(np.pi*np.clip((z-40)/100,0,1)))/2
 r=np.c_[np.tile(np.linspace(21,37,n+1),(len(z),1)),37+(cap[:,None]-37)*np.arange(1,n+1)/n]
 ids=np.arange(r.size).reshape(r.shape)
 a,b,c,d=ids[:-1,:-1],ids[:-1,1:],ids[1:,:-1],ids[1:,1:]
 tri=np.concatenate([np.stack([a,b,d],axis=-1).reshape(-1,3),np.stack([a,d,c],axis=-1).reshape(-1,3)])
 verts=np.c_[r.ravel(),np.repeat(z,r.shape[1])]
 fig,axes=plt.subplots(1,4,figsize=(11.6,4.2),sharey=True,gridspec_kw={'wspace':.16})
 for ax,name in zip(axes,dict.fromkeys(t['material'] for t in rows)):
    data=[t for t in rows if t['material']==name];sub=tri[[int(t['triangle']) for t in data]]
    assert np.allclose(verts[sub].mean(1),np.array([[t['r_mm'],t['z_mm']] for t in data],float))
    h=ax.tripcolor(mtri.Triangulation(*verts.T,triangles=sub),facecolors=[float(t['field_kV_mm']) for t in data],cmap='viridis',vmin=0,vmax=12,edgecolors='face',linewidths=.15)
    ax.set_aspect('equal');ax.set_xlim(36,86);ax.set_ylim(40,100);ax.set_xticks([37,57,77]);ax.set_xlabel('r（mm）\n'+name,fontsize=11)
 axes[0].set_ylabel('z（mm）')
 cb=fig.colorbar(h,ax=axes.tolist(),fraction=.03,pad=.022,shrink=.66);cb.set_label('场强（kV/mm）')
 return fig
def joint(rows):
 fig,axes=plt.subplots(1,3,sharey=True,figsize=(11.4,4.4),gridspec_kw={'wspace':.12})
 for i,(a,t) in enumerate(zip(axes,[30,50,70])):
    a.set_xlim(.133,.23);a.set_ylim(75,153);a.set_yticks([80,100,120,140]);a.set_xticks([.14,.17,.20,.23])
    a.fill_between([.17,.23],100,153,color='#e5f4ed');a.axvline(.17,color='#497762',ls='--',lw=1);a.axhline(100,color='#497762',ls='--',lw=1)
    for j,r in enumerate(q for q in rows if int(q['temp'])==t):
        a.scatter(float(r['conductivity']),float(r['field']),s=40,marker='os^DvPX'[j],color=colors[j],edgecolor='white',linewidth=.55,zorder=3,label=r['name'])
    a.set_xlabel('导热率［W/(m·K)］\n'+str(t)+' ℃',fontsize=11)
 axes[0].set_ylabel('直流特征击穿场强（kV/mm）')
 fig.legend(*axes[0].get_legend_handles_labels(),ncol=4,loc='lower center',bbox_to_anchor=(.51,.89),fontsize=10.5,columnspacing=1.4,handletextpad=.35)
 return fig
with PdfPages(P/'论文原图合集.pdf') as book:
 for v in idx:
    k=v['id'];name=v['title'];path=P/'数据'/(name+'.csv')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==v['sha256'],name
    with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    cols=list(rows[0])
    if k=='J01':fig=joint(rows)
    elif k=='T02':fig=errors(rows)
    elif k=='T04':fig=field(rows)
    elif cols[0] in ['类别','案例']:fig=bars(k,rows,cols)
    else:fig=curves(k,rows,cols)
    assert not fig.texts and all(not a.get_title() and not a.texts for a in fig.axes)
    for ext in ['PNG','PDF','SVG']:fig.savefig(P/ext/(name+'.'+ext.lower()),dpi=300,facecolor='white')
    book.savefig(fig,bbox_inches='tight',pad_inches=.12);plt.close(fig)
print('OK',len(idx))

