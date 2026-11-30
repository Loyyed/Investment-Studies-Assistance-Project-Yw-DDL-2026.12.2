from pathlib import Path
from decimal import Decimal as D
import csv,json,sys,html
O=Path(__file__).resolve().parent;B=Path(sys.argv[1]);P=O/'新增同源图';P.mkdir(exist_ok=True)
rows=list(csv.DictReader((B/'第二轮/经营桥明细.csv').open(encoding='utf-8-sig')));data=[]
def get(b,y,k):return next(r for r in rows if r['计算段']==b and r['数据期']==str(y) and r['项目']==k)
def val(r):
 data.append(r);return D(r['精确结果'])
groups=['平面解决方案','管材解决方案','三维解决方案','其他'];gp=[val(get('B04','2024→2025',g+'·毛利变化'))/D(1000000) for g in groups];total=sum(gp)
R={y:sum(val(get('B04',y,g+'·收入')) for g in groups) for y in [2024,2025]};C={y:sum(val(get('B04',y,g+'·成本')) for g in groups) for y in [2024,2025]}
M={y:(R[y]-C[y])/R[y] for y in R};scale=(R[2025]-R[2024])*(M[2024]+M[2025])/2;rate=(M[2025]-M[2024])*(R[2024]+R[2025])/2
assert scale+rate==total*1000000
cap=[]
for y in range(2019,2026):
 rr=val(get('B01',y,'营业收入'));cc=val(next(r for r in rows if r['计算段']=='B01' and r['数据期']==str(y) and '购建' in r['项目']));cap.append((y,cc/D(1000000),cc/rr*100))
def text(x,y,t,size=22):return f'<text x="{x}" y="{y}" font-size="{size}">{html.escape(str(t))}</text>'
def save(name,title,b,h=550):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}"><title>{title}</title><rect width="1000" height="{h}" rx="24" fill="#f0f8f5"/><g fill="#203f37" font-family="Microsoft YaHei,sans-serif" font-size="22">'+text(30,45,title,29)+b+'</g></svg>'
 (P/(name+'.svg')).write_text(s,encoding='utf8')
b=''
for i,(g,v) in enumerate(zip(groups,gp)):
 y=100+i*83;w=float(v)/max(map(float,gp))*530;b+=text(30,y+26,g)+f'<rect x="215" y="{y}" width="{w}" height="38" rx="9" fill="#6ba892"/>'+text(230+w,y+27,f'{v:.2f} | {v/total*100:.2f}%')
b+=text(30,462,'2024→2025；集团主营四场景；百万元。',19)+text(30,495,'分母：主营毛利增量304.82418017百万元；不同于2025现有毛利份额。',19)
save('场景毛利增量贡献','新增主营毛利分别来自哪些场景？',b)
vs=[(R[2024]-C[2024])/D(1000000),scale/D(1000000),rate/D(1000000),(R[2025]-C[2025])/D(1000000)];labs=['2024主营毛利','收入规模效应','毛利率效应','2025主营毛利'];b='';run=D(0)
for i,v in enumerate(vs):
 start=D(0) if i in [0,3] else run;end=start+v;y=420-float(max(start,end))/1900*310;hh=abs(float(v))/1900*310;x=55+i*240
 b+=f'<rect x="{x}" y="{y}" width="170" height="{hh}" rx="5" fill="'+('#c79567' if v<0 else '#6ba892')+'"/>'+text(x,y-12,f'{v:+.2f}' if i in [1,2] else f'{v:.2f}')+text(x,453,labs[i],20)
 if i!=3:run=end
b+=text(30,497,'2024→2025；集团主营；百万元；收入与毛利率交互项均分。',19)+text(30,524,'来源：2024年报p25/205、2025年报p27–28/221；B04元级收入及成本。',19)
save('主营毛利金额中点桥','毛利率下降，毛利额为什么还能增加？',b)
b='';pts=[]
for i,(y,v,p) in enumerate(cap):
 x=80+i*140;yy=420-float(p)/32*290;pts.append(f'{x},{yy}');b+=f'<circle cx="{x}" cy="{yy}" r="6" fill="#378b73"/>'+text(x-35,yy-18,f'{p:.2f}%',18)+text(x-25,453,y,18)+text(x-30,483,f'{v:.2f}',17)
b='<polyline points="'+' '.join(pts)+'" fill="none" stroke="#378b73" stroke-width="3"/>'+b+text(30,522,'上标：购建付现/合并收入；下标：购建百万元；2019—2025集团合并。',18)+text(30,550,'低购建含建设和付款节奏，不代表维护投入永久降低。来源：B01与成员二核验。',18)
save('七年购建历史','2025年的低购建付现可以长期延续吗？',b,580)
with (P/'新增图表取数.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(data)
(P/'新增图表计算.json').write_text(json.dumps(dict(grossIncrement=list(map(str,gp)),scale=str(scale),rate=str(rate),total=str(total*1000000),capex=[dict(year=y,capexMillion=str(v),ratioPct=str(p)) for y,v,p in cap]),ensure_ascii=False,indent=2),encoding='utf8')
print('3同源图完成')
