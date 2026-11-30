from pathlib import Path
import os,sys,subprocess,shutil,re,json,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
OLD='柏楚电子证券投资图册11.26新版Version5';NAME='柏楚电子证券投资图册11.30新版'
subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'生成新增图.py'),str(ROOT/'报告留存处/柏楚电子证券投资图册11.26新版')],check=True)
OLDREPORT='柏楚电子证券投资分析报告11.26新版Version5.md';REPORT='柏楚电子证券投资分析报告11.30新版.md'
os.environ['PYTHONUTF8']='1';os.environ['PYTHONIOENCODING']='utf-8'
_old=ROOT/'报告留存处'/OLD
_history={p:p.read_bytes() for p in _old.rglob('*') if p.is_file()}
_oldreport=ROOT/'报告留存处'/OLDREPORT;_history[_oldreport]=_oldreport.read_bytes()
if '--reuse' not in sys.argv:subprocess.run([sys.executable,'-X','utf8','-B',str(HERE.parent/'member4_readerVersion5/rebuildVersion5.py')],check=True)
S=ROOT/'报告留存处'/OLD;D=ROOT/'报告留存处'/NAME
D.mkdir(parents=True,exist_ok=True)
shutil.copytree(S,D,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.zip'))
# Frozen inputs and historical handoffs retain source identity. Active presentation gets formal names.
for p in D.rglob('*'):
 if p.suffix not in ['.html','.md','.json'] or '冻结输入' in p.parts or '候选模型' in p.parts:continue
 t=p.read_text(encoding='utf-8-sig').replace(OLD,NAME).replace(OLDREPORT,REPORT)
 t=t.replace('indexVersion5.html','index.html').replace('READMEVersion5.md','README.md').replace('审阅入口Version5.html','审阅入口.html')
 p.write_text(t,encoding='utf8')
page=(D/'indexVersion5.html').read_text(encoding='utf8')
page=re.sub(r'<title>.*?</title>','<title>柏楚电子证券投资图册11.30新版</title>',page,count=1)
page=page.replace('Version5 · 2026-11-30 · 成员四整合待团队审核','11.30新版 · 2026-11-30 · 四人成果完整合并').replace('<h1>从加工优势，到历史现金与候选估值</h1>','<h1>柏楚电子证券投资图册11.30新版</h1><p>从加工优势，到历史现金与候选估值</p>')
notice='用户2026-11-30已认可成员四工作并授权完整整合、验收与双分支发布。项目署名刘翔宇；实际执行为Codex实施Agent。D1-B完整采用，旧D2-A仅用于旧20%模型；N1-C完整展示新候选和对照，未指定新主模型。版本日2026-11-30；新候选资料及估值日2026-11-12上海收盘，96.20元未复权含权价格与405,984,426股匹配。实际发布时间见发布回执。'
page=page.replace('</header>','<p>'+notice+'</p><p><a href="协作深化/11.30整合/四人成果逐项采用总表.csv">四人成果114项采用总表</a> · <a href="协作深化/11.30整合/验收与授权.md">本轮授权、核验与缺口</a></p></header>',1)
md=(S.parent/OLDREPORT).read_text(encoding='utf8').replace(OLD,NAME).replace(OLDREPORT,REPORT).replace('indexVersion5.html','index.html').replace('审阅入口Version5.html','审阅入口.html')
md=re.sub(r'^# .*', '# 柏楚电子证券投资分析报告11.30新版',md,count=1)
md=md.replace('并非最终批准。','原候选主次不由整合发布自动改变。',1)
md=md.replace('\n\n[交互图册]', '\n\n署名 刘翔宇。'+notice+'\n\n[交互图册]',1)
extra=[(3,'场景毛利增量贡献','平面贡献当前主营毛利最多，新增毛利另按2024→2025各场景增量比较。四场景分别贡献124.16、78.56、23.14和78.96百万元，分母为主营毛利增量304.82百万元。'),(5,'主营毛利金额中点桥','毛利金额增长与毛利率下降可以同时发生。按中点法，收入规模贡献355.54百万元，毛利率项贡献−50.72百万元，合计304.82百万元；金额桥不能与毛利率百分点桥相加。'),(8,'七年购建历史','七年购建显示投入存在阶段波动。2025年35.20百万元仅占当年合并收入1.60%，不能直接代表维护所需资本；候选剩余项目付款691.40百万元另按2027／2028的55／45条件安排。')]
for n,key,explain in extra:
 rel='新增图表/'+key+'.svg';(D/'新增图表').mkdir(exist_ok=True);shutil.copy2(HERE/'新增同源图'/(key+'.svg'),D/rel)
 caption='问题：'+key+'如何解释经营变化？集团合并；2019–2025或2024→2025；人民币百万元；适用分母及公式见新增图表取数.csv；来源B01/B04与原格ID。'+explain
 fig='<figure class="new-history"><a href="'+rel+'"><img src="'+rel+'" alt="'+key+'"></a><figcaption>'+caption+'</figcaption></figure><p>'+explain+'</p>'
 pat=r'(<section[^>]*id="ch'+str(n).zfill(2)+r'"[^>]*>)(.*?)(</section>)'
 page=re.sub(pat,lambda m:m[1]+m[2]+fig+m[3],page,count=1,flags=re.S)
 nextid=n+1;anchor='<a id="ch'+str(nextid).zfill(2)+'"></a>'
 block='\n\n!['+key+']('+NAME+'/'+rel+')\n\n*'+caption+'*\n\n'+explain+'\n\n'
 md=md.replace(anchor,block+anchor,1)
page=page.replace('</style>','.new-history{max-width:100%;overflow:auto}.new-history img{display:block}.new-history figcaption{min-width:0;overflow-wrap:anywhere}</style>',1)
page=page.replace('[E13–E15]','<a href="#E13">E13–E15</a>');md=md.replace('[E13–E15]','[E13–E15](#E13)')
md=re.sub(r'id="([ES]\d+)"',lambda m:'id="'+m[1].lower()+'"',md)
md=re.sub(r'\(#([ES]\d+)\)',lambda m:'(#'+m[1].lower()+')',md)
(D/'index.html').write_text(page,encoding='utf8');(S.parent/REPORT).write_text(md,encoding='utf8')
# Redirect aliases preserve historical review/source names without competing formal entrypoints.
(D/'indexVersion5.html').write_text('<meta charset="utf-8"><meta http-equiv="refresh" content="0;url=index.html"><a href="index.html">11.30正式图册</a>',encoding='utf8')
(D/'审阅入口.html').write_text((D/'审阅入口Version5.html').read_text(encoding='utf8').replace('<title>整合审阅Version5</title>','<title>11.30采用与模型对照</title>'),encoding='utf8')
A=D/'协作深化/11.30整合';A.mkdir(parents=True,exist_ok=True)
for f in ['四人成果逐项采用总表.csv','四人成果逐项采用总表.json','新增三图与解释.md','动态Fact核验.json','新增来源元数据核验.json','验收与授权.md']:
 shutil.copy2(HERE/f,A/f)
for folder in ['model','regression','成员二正式原稿']:shutil.copytree(HERE/folder,A/folder,dirs_exist_ok=True)
for f in (HERE/'新增同源图').glob('*.csv'):shutil.copy2(f,D/'新增图表'/f.name)
shutil.copy2(HERE/'新增同源图/新增图表计算.json',D/'新增图表/新增图表计算.json')
shutil.copytree(ROOT/'报告留存处/柏楚电子证券投资图册11.26新版/协作深化/成员一',A/'成员一原稿',dirs_exist_ok=True)
readme='# 柏楚电子证券投资图册11.30新版\n\n'+notice+'\n\n[完整图册](index.html) · [报告](../'+REPORT+') · [四人采用总表](协作深化/11.30整合/四人成果逐项采用总表.csv) · [实际验收与缺口](协作深化/11.30整合/验收与授权.md)\n\n完整解压后打开本目录index.html。正文、17图、六候选表、完整历史表、候选数据和局部WACC/g工具均可断网使用。公开原件全文和历史GitHub链接需联网，原包和私人会话不入包。模型与历史Version5各自保留身份。\n\n完整仓库重建入口：docs/collaboration/members/lihuiyang/member4_reader1130/rebuild.py。先生成旧模型中间稿，再以成员三候选覆盖第9—11章和计算器，最后生成11.30正式入口及固定时间ZIP。首次模型重建按指纹恢复两份员工权利原件到忽略缓存；不随公开包分发原件。\n'
(D/'README.md').write_text(readme,encoding='utf8')
meta=json.loads((D/'来源与版本Version5.json').read_text(encoding='utf8'));meta.update(version='11.30新版',date='2026-11-30',candidate_status='N1-C完整展示；用户认可内容整合与发布，未指定新主模型',authorization='2026-11-30用户明确认可成员四并授权完整合并发布',member4_source='f8d3ff8e971c5b7df9f7d99302a69903c4fde3dd')
(D/'来源与版本11.30.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
archive=D/(NAME+'_离线包.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p,arc in [(D.parent/REPORT,REPORT),*[(p,NAME+'/'+p.relative_to(D).as_posix()) for p in sorted(D.rglob('*')) if p.is_file() and p.suffix!='.zip' and '__pycache__' not in p.parts]]:
  item=zipfile.ZipInfo(arc,date_time=(2026,11,30,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,p.read_bytes())
for p,data in _history.items():p.write_bytes(data)
print(json.dumps(dict(zip=archive.name,sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),size=archive.stat().st_size),ensure_ascii=False))
