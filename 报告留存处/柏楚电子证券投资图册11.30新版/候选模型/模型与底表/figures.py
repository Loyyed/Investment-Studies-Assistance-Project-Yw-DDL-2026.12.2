"""Static report figures from the delivered candidate model; Python/Matplotlib only."""
import os,tempfile,json
from pathlib import Path
H=Path(__file__).resolve().parent
# All regenerable caches and audit overlays remain in the task temporary directory.
T=Path(os.environ['BOCHU_FIGURE_QA']) if 'BOCHU_FIGURE_QA' in os.environ else Path(tempfile.mkdtemp(prefix='bochu-member3-fig-'))
os.environ.setdefault('MPLCONFIGDIR',str(T/'mpl'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties,fontManager
import sys
skill=T/'optional-figure-audit'
if skill.exists():sys.path.insert(0,str(skill))
try:from audit_panel_alignment import require_matplotlib_panel_alignment
except ImportError:require_matplotlib_panel_alignment=None
font=Path(os.environ.get('BOCHU_CHINESE_FONT','C:/Windows/Fonts/msyh.ttc'))
if font.exists():fontManager.addfont(str(font));family=FontProperties(fname=str(font)).get_name()
else:family='sans-serif'
plt.rcParams.update({'font.family':family,'font.size':9,'axes.titlesize':11,'axes.labelsize':9,
 'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'xtick.labelsize':8,'ytick.labelsize':8,
 'legend.frameon':False,'svg.fonttype':'none','svg.hashsalt':'bochu-member3-Version5','pdf.fonttype':42,'axes.unicode_minus':False})
m=json.loads((H/'模型.json').read_text());out=H.parent/'图表';out.mkdir(exist_ok=True)
styles={'stress':('#626b73','--'),'base':('#214f7b','-'),'improve':('#268c82','-.')}

def save(fig,name):
    fig.canvas.draw()
    if require_matplotlib_panel_alignment:
        require_matplotlib_panel_alignment(fig,json_out=str(T/(name+'.alignment.json')),overlay_svg=str(T/(name+'.alignment.svg')),strict=True)
    fig.savefig(out/(name+'.pdf'),facecolor='white')
    fig.savefig(out/(name+'.svg'),facecolor='white',metadata={'Date':None})
    fig.savefig(out/(name+'.png'),dpi=360,facecolor='white')
    plt.close(fig)

fig,ax=plt.subplots(figsize=(7.2,3.8));fig.subplots_adjust(left=.11,right=.97,bottom=.20,top=.86)
ax.axvspan(2031.5,2036.5,color='#eef2f5',zorder=0)
ax.axhline(0,color='#b3bac0',lw=.7)
for key in ['stress','base','improve']:
    s=m['scenarios'][key];rows=s['valuation_cash']['cash_schedule'][1:]
    x=[r['year'] for r in rows]+[2037];y=[float(r['dcf_fcff']) for r in rows]+[float(s['valuation_cash']['stable_first']['fcff'])]
    col,ls=styles[key];ax.plot(x,y,color=col,linestyle=ls,lw=2 if key=='base' else 1.5,marker='o',ms=3,label=s['label'],zorder=3)
ax.set(xlim=(2026.7,2037.3),ylim=(-120,1900),xticks=[2027,2029,2031,2033,2035,2037],ylabel='企业FCFF（百万元）',xlabel='预测年度')
ax.set_title('增长需要先支付项目与资源投入',loc='left',pad=12)
ax.text(2034,1800,'2032—2036过渡',ha='center',va='center',fontsize=8,color='#4e5d69')
ax.legend(loc='upper left',bbox_to_anchor=(0,1.0),ncol=3,fontsize=8,handlelength=2.4)
ax.set_yticks([0,500,1000,1500]);ax.grid(axis='y',alpha=.18,lw=.5)
save(fig,'图8-1_企业现金路径')

fig,ax=plt.subplots(figsize=(7.2,3.4));fig.subplots_adjust(left=.12,right=.97,bottom=.22,top=.83)
labels=['压力','基准','改善'];keys=['stress','base','improve'];values=[float(m['scenarios'][k]['equity_bridge']['per_share']) for k in keys]
ax.barh([0,1,2],values,color=[styles[k][0] for k in keys],height=.46)
ax.axvline(96.2,ymin=0,ymax=.80,color='#8a4d46',lw=1.4,linestyle='--')
ax.text(96.2,2.76,'含权收盘 96.20',ha='center',va='bottom',fontsize=9,color='#8a4d46')
for i,v in enumerate(values):ax.text(v+1.2,i,f'{v:.2f}',va='center',fontsize=9,color='#263744')
ax.set(yticks=[0,1,2],yticklabels=labels,xlim=(0,110),ylim=(-.6,3.15),xlabel='人民币元／股')
ax.set_title('三条经营路径均未达到同日价格',loc='left',pad=14)
ax.vlines([20,40,60,80,100],-.6,2.35,color='#aab4bd',alpha=.25,lw=.5,zorder=0);ax.set_axisbelow(True)
save(fig,'图8-2_价值与价格')
print('已导出两图PNG/SVG/PDF；QA目录',T)
