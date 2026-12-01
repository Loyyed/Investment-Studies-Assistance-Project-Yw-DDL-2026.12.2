from pathlib import Path
import re,json,csv,shutil,zipfile,hashlib,html,sys,os
from decimal import Decimal as D
from bs4 import BeautifulSoup as BS
import mistune
R=Path(__file__).resolve().parents[5];H=Path(__file__).parent
OLD='柏楚电子证券投资图册11.30新版';NAME='柏楚电子证券投资图册11.30日晚新版';REPORT='柏楚电子证券投资分析报告11.30日晚新版.md'
import subprocess
cfg=json.loads((H/'build-config.json').read_text(encoding='utf8'))
for p,digest in cfg['input_sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==digest,('原11.30输入变化',p)
subprocess.run([sys.executable,'-X','utf8',str(H/'diagnose.py')],check=True,stdout=subprocess.DEVNULL)
S=R/'报告留存处'/OLD;A=S.parent/NAME;A.mkdir(exist_ok=True)
shutil.copytree(S,A,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.zip'))
Q=A/'晚新版复核';Q.mkdir(exist_ok=True)
for f in ['本轮验收.json','经济假设候选对照.csv','经济假设候选对照.json','独立数字底稿.json']:shutil.copy2(H/f,Q/f)
# 未修改冻结公式或成员原稿；完整敏感性计算路径单独交付
shutil.copy2(H/'敏感性完整路径.json',Q/'敏感性完整路径.json')
md=(S.parent/'柏楚电子证券投资分析报告11.30新版.md').read_text(encoding='utf8').replace(OLD,NAME)
page=(S/'index.html').read_text(encoding='utf8').replace(OLD,NAME).replace('柏楚电子证券投资分析报告11.30新版.md',REPORT)
md=md.replace('# 柏楚电子证券投资分析报告11.30新版','# 柏楚电子证券投资分析报告11.30日晚新版',1)
notice='版本日2026年11月30日。署名刘翔宇；实际执行为Codex实施Agent。D1-B完整采用，旧D2-A仅用于旧20%模型，N1-C完整展示成员三候选及对照，未指定新主模型。资料和估值窗口为2026年11月12日上海收盘，96.20元为当日未复权含权历史价，匹配405,984,426股。'
md=re.sub(r'(?s)(^# .*?\n).*?(\[交互图册\])',lambda m:m[1]+'\n'+notice+'\n\n'+m[2],md,count=1)
soup=BS(page,'html.parser');head=soup.find('header')
for p in list(head.find_all('p')):
 if any(x in p.get_text() for x in ['D1-B','用户2026','不是已批准']):p.decompose()
p=soup.new_tag('p');p.string=notice;head.append(p)
replacements={
'**按N1-C暂不指定新主模型。以下完整呈现成员三候选，不以旧D2-A批准新稳定组。**':'',
'按N1-C，新模型完整展示为候选，暂不指定新的主模型；旧20%及D2-A留在独立历史版本中。':'',
'按N1-C暂不指定新主模型，新增案例先用于判断条件是否更有依据。':'新增案例用于检验经营条件。',
'主营利润的主要来源':'主营毛利的主要来源',
'它们均不等于已被本人批准的永久经济事实。':'',
'两者均不保证短期股价上涨。':'',
'不为维持旧数调整参数。':'',
'拒绝沿用旧全年目标所隐含的90.19%':'旧全年目标所隐含的第四季毛利率为90.19%',
'FCFF另从核心NOPAT':'FCFF另从全范围NOPAT',
'旧85.09元条件模型与旧冻结92.76元模型分别列作版本对照，不进入新版压力—改善区间。':'',
}
page=str(soup)
for x,y in replacements.items():md=md.replace(x,y);page=page.replace(x,y)
soup=BS(page,'html.parser');render=mistune.create_markdown(escape=False,plugins=['table'])
def frag(t):return BS(render(t),'html.parser')
def insert_before_close(n,t):
 sec=soup.find(id='ch%02d'%n)
 for node in list(frag(t).contents):sec.append(node)
 global md
 if n<11:md=md.replace('<a id="ch%02d"></a>'%(n+1),t+'\n\n<a id="ch%02d"></a>'%(n+1),1)
 else:md=md.replace('## 新候选主要来源',t+'\n\n## 新候选主要来源',1)
# 八列表：元级B04，金额百万元
rows=list(csv.DictReader((S/'新增图表/新增图表取数.csv').open(encoding='utf-8-sig')))
def v(y,k):return D(next(x['精确结果'] for x in rows if x['计算段']=='B04' and x['数据期']==str(y) and x['项目']==k))
groups=['平面解决方案','管材解决方案','三维解决方案','其他'];rr={y:[v(y,g+'·收入') for g in groups] for y in [2024,2025]};gp={y:[v(y,g+'·收入')-v(y,g+'·成本') for g in groups] for y in [2024,2025]}
dr=sum(rr[2025])-sum(rr[2024]);dg=sum(gp[2025])-sum(gp[2024]);assert dg==D('304824180.17')
cols=['场景','2025主营收入','2025主营毛利额','2025主营毛利占比','2024→2025主营收入增量','主营毛利增量','主营收入增量贡献','主营毛利增量贡献'];table='| '+' | '.join(cols)+' |\n| '+' | '.join(['---']*8)+' |\n';growth=[]
for j,g in enumerate(groups):
 x=[g,f'{rr[2025][j]/1000000:.2f}',f'{gp[2025][j]/1000000:.2f}',f'{gp[2025][j]/sum(gp[2025])*100:.2f}%',f'{(rr[2025][j]-rr[2024][j])/1000000:.2f}',f'{(gp[2025][j]-gp[2024][j])/1000000:.2f}',f'{(rr[2025][j]-rr[2024][j])/dr*100:.2f}%',f'{(gp[2025][j]-gp[2024][j])/dg*100:.2f}%'];table+='| '+' | '.join(x)+' |\n';growth.append(dict(zip(cols,x)))
table+='| 合计 | '+f'{sum(rr[2025])/1000000:.2f} | {sum(gp[2025])/1000000:.2f} | 100.00% | {dr/1000000:.2f} | {dg/1000000:.2f} | 100.00% | 100.00% |\n'
growth.append(dict(zip(cols,['合计',f'{sum(rr[2025])/1000000:.2f}',f'{sum(gp[2025])/1000000:.2f}','100.00%',f'{dr/1000000:.2f}',f'{dg/1000000:.2f}','100.00%','100.00%'])))
md=re.sub(r'(?m)^\| 场景[^\n]*\n(?:\|[^\n]*\n)+',table,md,count=1)
t=soup.find(id='ch03').find('table');t.replace_with(frag('<div class="table-scroll">'+render(table)+'</div>'))
with (Q/'增长八列表.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,cols);w.writeheader();w.writerows(growth)
# 逐图独立元数据；分析文字保留正文一份
captions={3:'对象：2024→2025集团主营四场景；单位：人民币百万元。贡献分母为主营毛利增量304.82418017百万元。来源：B04，2024年报p25/205、2025年报p27—28/221。',5:'对象：2024→2025集团主营；单位：人民币百万元。规模项=(R1−R0)×(M0+M1)/2；毛利率项=(M1−M0)×(R0+R1)/2。来源：B04，无比例分母。',8:'对象：2019—2025集团合并；金额单位：人民币百万元。比例分母为当年合并营业收入，分子为购建长期资产付现。来源：B01，2024年报p117/185、2025年报p130/202。'}
for n,cap in captions.items():
 fig=soup.find(id='ch%02d'%n).find('figure',class_='new-history');fc=fig.find('figcaption');fc.clear();fc.append(cap+' ');link=soup.new_tag('a',href='新增图表/新增图表取数.csv');link.string='元级取数CSV';fc.append(link)
 md=re.sub(r'\*问题：'+{3:'场景毛利增量贡献',5:'主营毛利金额中点桥',8:'七年购建历史'}[n]+r'.*?\*', '*'+cap+'* [元级取数CSV]('+NAME+'/新增图表/新增图表取数.csv)',md,count=1)
# 来源页码三处同步
pages={'E09':'2023 p105—106、184；2024 p112—113、153、205','E10':'2025 p125—126、222—224、236','E13':'2022 p106—108、182—183；2024 p116—117、213—214；2025 p129—131、228—230','E14':'2024 p108—109、185；2025 p121—122、188、202'}
for key,pagestr in pages.items():
 tr=soup.find(id=key);tr.find_all('td')[2].append('；补充核对：'+pagestr)
 md=re.sub(r'(?m)^(\| <a id="'+key.lower()+r'"></a>'+key+r' \|)[^|]*',lambda m:m[1]+' '+pagestr+' ',md)
f=A/'第三轮/主张来源映射.csv';mapping=list(csv.DictReader(f.open(encoding='utf-8-sig')))
for row in mapping:
 if row['证据ID'] in pages:row['PDF物理页']=pages[row['证据ID']]
with f.open('w',encoding='utf-8-sig',newline='') as z:w=csv.DictWriter(z,list(mapping[0]));w.writeheader();w.writerows(mapping)
transfer='2024年研发生产中心项目转入固定资产166.24516377百万元，工程进度100%；年报p185“重要在建工程项目本期变动情况”按项目行和转固列披露，工程累计投入占预算84.96%与工程进度属于不同指标。前期建设进入使用，会转为折旧和维护需求，转固时点与按合同付款时点分别影响资产和现金。2025年报p202将重要在建工程变动列为不适用，不能据此把当年购建付现当作永久维护预算；后续预测分别列维护、扩张和项目付款。[E14](#e14)'
insert_before_close(8,transfer)
shutil.copy2(R/'报告留存处/柏楚电子证券投资图册11.26新版/协作深化/11.26整合/逐条采用表.csv',A/'协作深化/11.26整合/逐条采用表.csv')
shutil.copy2(R/'报告留存处/柏楚电子证券投资图册11.26新版/第一轮/年报索引.csv',A/'第一轮/年报索引.csv')
# 支持文档8处修正；原稿不改
f=A/'协作深化/11.26整合/逐条采用表.md';z=f.read_text(encoding='utf8').replace('../成员一/','../11.30整合/成员一原稿/').replace('(逐条采用表.csv)','(逐条采用表.csv)');f.write_text(z,encoding='utf8')
f=A/'协作深化/11.30整合/新增三图与解释.md';f.write_text(f.read_text(encoding='utf8').replace('新增同源图/','../../新增图表/'),encoding='utf8')
# 局部结论，插在下一同级标题前
local={7:['工艺库、接口和现场服务支持经验复用；节省工时的幅度仍由同机型试切记录检验。','宏石的多来源采购和嘉泰的返利变化表明，持续采购同时受适配、规格和成交条件影响。','软硬协同的价值落实到具体整机配置及验收，同一控制系统仍存在切割头选配。','持续采购留下的扣返毛利承担产品与服务成本，规模增长要转为费用后经营收益才有经济价值。','备货、应收和折扣结算决定回款节奏，资本付款进一步约束可供股东使用的现金。','集团毛利、利润与经营现金同步增长，但费用和占款吸收增量，历史产出支持现金创造能力。','新业务的商业价值以工件验收、跨客户重复交付及实际回款识别。','同规格留用、净价、服务效率和资本回报共同决定护城河判断的调整。'],9:['五组收入预测与销管研预算共同决定经营利润，2026起点由前三季实绩和第四季预测拼接。','项目、支持、营运余额和必要现金共同决定FCFF，净利润增长不能代替现金兑现。'],10:['稳定利润、资源强度和增长共同决定再投资，约27.96%的新增回报由2037利润增量与2036投入推导。','同日经营价值加净金融资产、扣债务及其他权利后归属普通股，再除405.984426百万股得到每股值。','指定增长延伸可回代96.20元，需同时承担费用、占款与资本代价，数值根只代表该条经营路径。']}
records=[]
for n,lines in local.items():
 sec=soup.find(id='ch%02d'%n);heads=sec.find_all(['h2','h3']);heads=[h for h in heads if h.get_text().strip()][:len(lines)]
 for j,(hd,line) in enumerate(zip(heads,lines)):
  pp=soup.new_tag('p',attrs={'class':'local-conclusion'});pp.string=line
  nxt=heads[j+1] if j+1<len(heads) else None
  if nxt:nxt.insert_before(pp)
  else:sec.append(pp)
  # markdown insert before next heading in this chapter only
  start=md.index('<a id="ch%02d"></a>'%n);end=md.index('<a id="ch%02d"></a>'%(n+1))
  body=md[start:end];hs=list(re.finditer(r'(?m)^### .*$',body))
  pos=hs[j+1].start() if j+1<len(hs) else len(body)
  body=body[:pos]+line+'\n\n'+body[pos:];md=md[:start]+body+md[end:]
  records.append({'chapter':n,'section':hd.get_text(),'conclusion':line})
# 价差解释与同源图
sensitivity=json.loads((H/'经济假设候选对照.json').read_text(encoding='utf8'))
comparison='| 候选路径 | 改动幅度与依据 | 每股元 | 较基准元 |\n|---|---|---:|---:|\n'
for row in sensitivity:comparison+='| '+row['候选']+' | '+row['改动与依据']+' | '+f"{D(row['每股元']):.2f}"+' | '+f"{D(row['较基准元']):+.2f}"+' |\n'
explain='''### 估值为何低于同日价格

基准经营价值13,924.208767百万元，对应每股34.297396元；净权益桥5,667.711497百万元，对应13.960416元，合计48.257812元。权益桥加入估值日现金金融资产，扣必要现金、短债、租赁、票据融资、少数及过去服务员工权利；含权分红扣除与受领权加回同额，避免丢失同日权利。96.20元为2026年11月12日历史含权价，条件价值差为−49.84%。

![经营价值与权益桥](新增图表/价差解释.svg)

对象：柏楚基准候选普通股；期间：2026年11月12日估值窗口；单位：元/股；分母：405.984426百万股；来源：同版模型权益桥，取数见晚新版复核/独立数字底稿.json。

基准2026—2031收入复合增长8.493871%。毛利和费用路径、2027—2028项目支付、2032—2035资本补足共同限制现金。稳定支持强度4%和稳定资源/收入0.8属于条件；长期新增回报27.96%高于WACC，整套假设不能笼统称为保守。最强替代解释是工艺复用和费用化研发可支持更轻的资源投入，新应用复制又能延长增长；必须以净价、服务效率、回款与资产使用率同时验证。

2027—2031增长资本=max(项目付款,收入增量/资本效率)，项目外资本只补足差额，691.40百万元没有在该下限外重复相加。2032后固定净资源目标从约0.364升至0.8，采用期初已含项目的净资产滚动，账面上只扣余额增加；经济上是否还需要如此大的能力补足没有独立扩产预算支持。资源0.5候选检验这项分歧。组内毛利收窄、费用上升、税率20%和支持下降各有不同传导，但对新业务交付负担的证据存在重合；联合路径不同时叠加全部有利参数。

以下均从经营模型重新生成利润、折旧、占款、资本、必要现金及权益桥，保留N1-C身份。参数幅度是研究测试尺度，实际选择依赖表中所列资料，未登记用户采纳。

'''+comparison+'\n[完整候选路径及逐年计算](晚新版复核/敏感性完整路径.json) · [候选取数CSV](晚新版复核/经济假设候选对照.csv)\n\n'
# markdown图片及相对链接需加目录；HTML保持图册根
insert_before_close(10,explain.replace('](新增图表/',']('+NAME+'/新增图表/').replace('](晚新版复核/',']('+NAME+'/晚新版复核/'))
sec=soup.find(id='ch10')
for a in sec.find_all(['a','img']):
 for attr in ['href','src']:
  if a.has_attr(attr) and __import__('urllib.parse',fromlist=['unquote']).unquote(a[attr]).startswith(NAME+'/'):a[attr]=__import__('urllib.parse',fromlist=['unquote']).unquote(a[attr])[len(NAME)+1:]
svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 380"><rect width="1000" height="380" rx="25" fill="#eef8f3"/><g font-family="Microsoft YaHei,sans-serif" fill="#234d3e"><text x="35" y="55" font-size="29">48.26元如何形成，与96.20元差在哪里？</text>'
for j,(lab,val,col) in enumerate([('经营价值/股',34.297396,'#6ba892'),('权益桥净额/股',13.960416,'#a9cdbc'),('条件价值/股',48.257812,'#438e72'),('11月12日历史含权价',96.20,'#c89f72')]):
 y=90+j*60;svg+=f'<text x="30" y="{y+23}" font-size="19">{lab}</text><rect x="255" y="{y}" width="{val*6}" height="32" rx="8" fill="{col}"/><text x="{265+val*6}" y="{y+24}" font-size="20">{val:.2f}</text>'
svg+='<text x="35" y="365" font-size="17">2026-11-12；元/股；405.984426百万股；同版权益桥。候选价值差−49.84%。</text></g></svg>'
(A/'新增图表/价差解释.svg').write_text(svg,encoding='utf8')
stock='股数桥为288,729,927→289,683,816→405,557,343→405,984,426股：2026年5月激励归属953,889股，6月每10股转增4股增加115,873,527股，10月激励归属427,083股。主要增量为公积转增，纯转增改变每股计量，原股东持股比例和总权益不因转增本身下降；两次激励归属及认购款才涉及真实权利变化。半年报p54—55、144及2026-044公告p2为核对入口。[S1](#s1)\n\n指定顺序桥85.085774→60.511704→46.996931→48.257812元依次展示股数/资料窗口、经营价值及权益范围调整。第一步的分母变换主要反映10转4的计量变化，不能称为等额价值损失。旧85.09是2025年末条件模型，旧92.76属于另一冻结窗口；该顺序桥不是同日市场价格归因。'
insert_before_close(10,stock)
# 删除被结论替代的纯过渡，保留实质段落
for n in [1,2]:
 sec=soup.find(id='ch%02d'%n);last=sec.find_all('p')[-1]
 if '下一章' in last.get_text():last.decompose()
md=re.sub(r'(?m)^(设备功能说明柏楚为什么有用。|采购、履约和收费说明了收入如何形成。).*\n','',md)
# 课程适配：经营正文、认识分层与真实责任分别进入活动入口
insert_before_close(4,(H/'course-governance.md').read_text(encoding='utf8'))
front=(H/'course-front.md').read_text(encoding='utf8');end=(H/'course-end.md').read_text(encoding='utf8')
md=md.replace('<a id="ch01"></a>',front+'\n\n<a id="ch01"></a>',1)
course=soup.new_tag('section',id='course-method');course.append(frag(front));soup.header.insert_after(course)
md+='\n\n'+end
course=soup.new_tag('section',id='course-responsibility');course.append(frag(end));soup.append(course)
cons=json.loads((H/'conclusions.json').read_text(encoding='utf8'));evidence=['E01','E03','E05','E07','E11','E13','E10','E14','S1','S1','S1'];accept=[]
for n,line in enumerate(cons,1):
 key=evidence[n-1];block='<a id="conclusion%02d"></a>\n\n'%n+line+' ['+key+'](#'+key.lower()+')'
 insert_before_close(n,block)
 sec=soup.find(id='ch%02d'%n)
 for a in sec.find_all('a'):
  if a.get('href')=='#'+key.lower():a['href']='#'+key
 line_no=md[:md.index(line)].count('\n')+1
 accept.append({'章节':n,'读者问题':sec.find(['h1','h2']).get_text(),'结论原文':line,'证据入口':key,'Markdown位置':REPORT+':'+str(line_no),'HTML锚点':'index.html#conclusion%02d'%n})
# HTML中新增小写来源链接接现有大写锚点
for a in soup.find_all('a',href=True):
 if re.fullmatch(r'#[es]\d+',a['href']):a['href']=a['href'].upper()
# 原稿冻结链接伴随导航：保留原字节，明确恢复映射
import subprocess
from urllib.parse import quote
tracked=subprocess.check_output(['git','-c','core.quotePath=false','ls-tree','-r','--name-only','41176f1608a45516f10ceda1a8183d1bda9f261f'],cwd=R,encoding='utf8').splitlines()

from urllib.parse import unquote,urlsplit
allfiles=[p for p in A.rglob('*') if p.is_file()];linkmap=[]
for p in A.rglob('*.md'):
 if p==Q/'归档路径导航.md':continue
 for raw in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',p.read_text(encoding='utf-8-sig')):
  u=urlsplit(raw.strip('<>'))
  if u.scheme or not u.path:continue
  target=(p.parent/unquote(u.path)).resolve()
  if target.is_file():continue
  matches=[q for q in allfiles if q.name==Path(unquote(u.path)).name]
  match=next((q for q in matches if '成员一原稿' in q.parts),matches[0] if matches else None)
  status='等效入口' if match else '原布局依赖；公开包缺失，需从原工程恢复'
  clean=re.sub(r'^(?:\.\./)+','',unquote(u.path))
  remote_matches=[q for q in tracked if q.endswith(clean)]
  remote_path=next((q for q in remote_matches if '11.26新版' in q and '/第四轮/' in q),remote_matches[0] if remote_matches else None)
  if not match and remote_path:
   status='原仓库恢复入口（联网）'
   recovery='https://github.com/Loyyed/Investment-Studies-Assistance-Project-Yw-DDL-2026.12.2/blob/41176f1608a45516f10ceda1a8183d1bda9f261f/'+quote(remote_path)
  else:recovery=os.path.relpath(match,Q).replace('\\','/') if match else '未恢复：'+unquote(u.path)
  linkmap.append({'来源':p.relative_to(A).as_posix(),'原引用':raw,'状态':status,'恢复目标':recovery})
nav='# 原稿与冻结输入伴随导航\n\n原稿保持原字节。下表逐项列出旧布局引用与可恢复入口；缺原件不伪造。完整核验应先读活动采用表，再循等效入口；私人会话和本地权威账本仅在原工程核，不公开。\n\n| 来源 | 原引用 | 处理与入口 |\n|---|---|---|\n'
for x in linkmap:nav+='| '+x['来源']+' | '+x['原引用']+' | '+('['+x['状态']+']('+x['恢复目标']+')' if '入口' in x['状态'] else x['恢复目标'])+' |\n'
(Q/'归档路径导航.md').write_text(nav,encoding='utf8');(Q/'归档路径映射.json').write_text(json.dumps(linkmap,ensure_ascii=False,indent=2),encoding='utf8')
# 审阅页新增来源筛选及核验导航
review=(A/'审阅入口.html').read_text(encoding='utf8').replace(OLD,NAME)
review=review+'<section><h2>晚新版新增原页与核验</h2><input id="eveningSourceFilter" placeholder="筛选E编号、页码或主题"><ul id="eveningSources">'+''.join('<li><a href="index.html#'+k+'">'+k+' '+v+'</a></li>' for k,v in pages.items())+'</ul><p><a href="晚新版复核/11章收束验收表.md">11章结论</a> · <a href="晚新版复核/归档路径导航.md">归档路径导航</a> · <a href="晚新版复核/估值三级核查.md">估值核查</a></p></section><script>document.getElementById("eveningSourceFilter").oninput=function(){document.querySelectorAll("#eveningSources li").forEach(x=>x.hidden=!x.textContent.includes(this.value))}</script></body>'
(A/'审阅入口.html').write_text(review,encoding='utf8')
for node in list(frag('[11章结论验收](晚新版复核/11章收束验收表.md) · [估值核查与缺口](晚新版复核/估值三级核查.md) · [归档路径导航](晚新版复核/归档路径导航.md)').contents):soup.header.append(node)
# 114采用项：按实际范围登记，不把归档等同正文
f=A/'协作深化/11.30整合/四人成果逐项采用总表.csv';adopt=list(csv.DictReader(f.open(encoding='utf-8-sig')))
for row in adopt:
 text=' '.join(row.values());row['晚新版落实']='原稿归档保留；核验见伴随导航' if any(k in text for k in ['原稿','附件','归档']) else '活动正文/表图沿用；R01—R06补正见晚新版复核'
with f.open('w',encoding='utf-8-sig',newline='') as z:w=csv.DictWriter(z,list(adopt[0]));w.writeheader();w.writerows(adopt)
(f.with_suffix('.json')).write_text(json.dumps(adopt,ensure_ascii=False,indent=2),encoding='utf8')
(Q/'11章收束验收表.json').write_text(json.dumps(accept,ensure_ascii=False,indent=2),encoding='utf8')
(Q/'长小节收束记录.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
t='# 11章收束验收表\n\n|章|读者问题|结论原文|证据|Markdown位置|HTML锚点|\n|---|---|---|---|---|---|\n'
for x in accept:t+='| '+' | '.join(str(v) for v in x.values())+' |\n'
(Q/'11章收束验收表.md').write_text(t,encoding='utf8')
for f in H.glob('*.md'):
 if f.name!='README.md':shutil.copy2(f,Q/f.name)
# 同步护城河图口径
for p in (A/'第三轮/charts').glob('moat*.svg'):
 t=p.read_text(encoding='utf8').replace('核心NOPAT','全范围NOPAT');p.write_text(t,encoding='utf8')
# 元数据和活动别名
meta=json.loads((A/'来源与版本11.30.json').read_text(encoding='utf8'));meta.update(version='11.30日晚新版',date='2026-11-30',executor='Codex实施Agent',review_status='实施自检；待审核Agent复核',new_primary_model_approved=False)
(A/'来源与版本11.30日晚.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
(A/'README.md').write_text('# '+NAME+'\n\n'+notice+'\n\n[图册](index.html) · [报告](../'+REPORT+') · [11章收束](晚新版复核/11章收束验收表.md) · [估值三级核查](晚新版复核/估值三级核查.md)\n\n完整解压后打开index.html；本地控件可断网。重建：docs/collaboration/members/lihuiyang/member4_reader1130_evening/rebuild.py。原11.30新版作为不可变输入保留；原稿和冻结输入不改。\n',encoding='utf8')
for t in soup.find_all('table'):
 if not t.find_parent(class_='table-scroll'):
  wrapper=soup.new_tag('div',attrs={'class':'table-scroll'});t.wrap(wrapper)
for img in soup.find_all('img'):
 if not img.find_parent('figure'):
  wrapper=soup.new_tag('div',attrs={'class':'plot'});img.wrap(wrapper)
page=str(soup);page=page.replace('</style>','.chapter-conclusion{border-left:4px solid #74ad91;padding:14px;background:#eef8f3}.local-conclusion{color:#315e4c}section{min-width:0} .table-scroll table{min-width:760px}</style>',1)
(A/'index.html').write_text(page,encoding='utf8');(A.parent/REPORT).write_text(md,encoding='utf8')
archive=A/(NAME+'_离线包.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p,arc in [(A.parent/REPORT,REPORT),*[(p,NAME+'/'+p.relative_to(A).as_posix()) for p in sorted(A.rglob('*')) if p.is_file() and p.suffix!='.zip' and '__pycache__' not in p.parts]]:
  item=zipfile.ZipInfo(arc,date_time=(2026,11,30,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,p.read_bytes())
print(json.dumps({'zip':archive.name,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'conclusions':len(accept),'localConclusions':len(records),'archivedPathIssues':len(linkmap)},ensure_ascii=False))
