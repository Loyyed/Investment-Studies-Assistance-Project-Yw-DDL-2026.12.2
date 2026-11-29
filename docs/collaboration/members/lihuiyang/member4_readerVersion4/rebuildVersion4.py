"""Versioned wrapper around the existing 11.26 unified build; local reader-review edition."""
from pathlib import Path
import os,sys,subprocess,shutil,json,re,hashlib,html,zipfile,difflib
from urllib.parse import unquote
ROOT=Path(__file__).resolve().parents[5]
HERE=Path(__file__).resolve().parent
REPORTS=ROOT/'.local/member4-v4-build/报告留存处';REPORTS.mkdir(parents=True,exist_ok=True)
BASE_NAME='柏楚电子证券投资图册11.26新版'
NAME=BASE_NAME+'Version4'
BASE=ROOT/'报告留存处'/BASE_NAME
DEST=REPORTS/NAME
REPORT=REPORTS/'柏楚电子证券投资分析报告11.26新版Version4.md'
AUDIT=DEST/'协作深化/成员四'
H=DEST/'协作深化/11.26整合'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8',newline='\n')
def jwrite(p,x):write(p,json.dumps(x,ensure_ascii=False,indent=2))
marker=ROOT/'.local/member4-v4-state/build-receiptVersion4.json'
if marker.exists():
 previous=json.loads(marker.read_text(encoding='utf-8'))
 for rel,digest in previous['editable_outputs'].items():
  p=ROOT/rel
  if p.exists() and sha(p)!=digest:raise RuntimeError('外部编辑须保留并另建Version5：'+rel)
if not DEST.exists():shutil.copytree(BASE,DEST,ignore=shutil.ignore_patterns('*.zip','__pycache__'))
AUDIT.mkdir(parents=True,exist_ok=True)
scripts=['第三轮/build.py','第四轮/build.py','第四轮/package.py','协作深化/11.26整合/rebuild.py','协作深化/11.26整合/finalize.py']
for rel in scripts:
 s=(BASE/rel).read_text(encoding='utf-8')
 s=s.replace('柏楚电子证券投资分析报告11.26新版','柏楚电子证券投资分析报告11.26新版Version4').replace(BASE_NAME,NAME)
 write(DEST/rel,s)
route_source=(BASE/'协作深化/11.26整合/依据与路线_报告源.md').read_text(encoding='utf-8').replace(BASE_NAME,NAME)
route_source=route_source.replace('11.25四轮独立审核按原记录保留。','11.25历史审核原文保留；第四轮记录署名刘翔宇，实际执行明确为Codex审核Agent，不能据此登记学生亲自审核。')
route_source=route_source.replace('用户已明确授权本版制作、技术验收后发布。','本轮授权继续补证、修正与准备选项，仅保存本地待审稿；旧发布授权不沿用。人工意见及范围见本版成员四问题处置表。')
write(H/'依据与路线_报告源.md',route_source)
for p in (BASE/'第三轮/chapters').glob('*.md'):shutil.copy2(p,DEST/'第三轮/chapters'/p.name)
def edit_ch(num,fn):
 p=DEST/f'第三轮/chapters/{num:02}.md';write(p,fn(p.read_text(encoding='utf-8')))
edit_ch(2,lambda s:re.sub(r'\bOEM\b','整机设备制造商（OEM）',s,count=1))
edit_ch(4,lambda s:re.sub(r'\bCFO\b','经营活动产生的现金流量净额（CFO）',s,count=1))
edit_ch(7,lambda s:s+'\n\n## 从护城河走向预测，需要保住哪些经营结果\n\n技术和工艺复用先影响设备制造商的选择；持续采购还要留下扣返后的毛利，并覆盖研发、现场服务和资金占用。因此下一章把这条机制拆成收入、组内毛利、费用、周转和投入五组约束，第九章再说明这些约束如何进入未来现金。采购案例没有直接给出续购率或新增资本回报，相关参数仍以条件假设表达。\n')
edit_ch(7,lambda s:re.sub(r'核心\s*EBIT','核心EBIT（本文剥离其他及金融收益后的经营利润）',s,count=1).replace('FCFF','企业自由现金流（FCFF，按本模型经营税与再投资口径计算）',1).replace('NOPAT','税后经营利润（NOPAT，按条件经营现金税计算）',1))
edit_ch(7,lambda s:re.sub(r'新增\s*ROIC','新增投入资本回报率（ROIC）',s,count=1))
edit_ch(8,lambda s:s.replace('历史材料最终支持怎样的经营判断，下一轮该预测什么？','历史材料支持怎样的经营判断，又对预测形成什么约束？').replace('第四轮变量','预测变量').replace('下一轮分别接权益归属、融资和估值日期。','估值章分别衔接权益归属、融资和条件价值日期。')+'\n\n**带着三个问题进入预测。** 增长是否仍靠相同场景和客户选择？增量毛利能否覆盖研发及服务？收现和购建会消耗多少资金？第九章按这三个问题解释已有模型，而不是把历史收入增速或单年低购建直接延伸。期末余额折算天数、维护投入和长期回报仍保留各自的代理与假设身份。\n')
edit_ch(8,lambda s:s.replace('第四轮已审模型','既有第四轮条件模型'))
definitions9='''本章的核心EBIT是按声明范围剥离其他及金融收益后的经营利润；NOPAT表示扣除模型经营现金税后的经营利润。企业自由现金流（FCFF）再加回折旧摊销（D&A），扣除现金购建和非现金营运资本的增加（ΔNWC）。这里的NWC按列明的应收、存货、预付款及应付、折扣、货款余额计算，尚非全部经营资本。历史CFO已含营运调节，不能在CFO之后再扣同一ΔNWC。随后用经营现金必要回报率（WACC）折现；稳定期增长率（g）与新增投入资本回报率（新增ROIC）共同约束再投资。'''
definitions10='''现金流折现（DCF）把未来经营现金折回条件起点。WACC是本模型用于经营现金折现的必要回报率，g是稳定期增长率；新增ROIC是新增投入所要求的资本回报条件。三者均为研究假设。终值代表显性预测期之后的经营现金价值，仍须扣除支持增长的再投资。市盈率（PE）、市净率（PB）和市销率（PS）分别使用利润、归母净资产和收入分母；本文的倍数价格网格也是条件试算。'''
definitions9+='''\n\n**周转与投入怎样阅读。** 历史应收折算包含应收账款净额、应收票据及应收款项融资，2025年末余额对应约45.48天；两端平均约40.18天，并非月均周转。存货同样为年末余额折算，约186.07天。模型48天应收、185天存货、60天应付仍为原情景条件。\n\n模型起点扣除了全部应付账款，其中2025年报p213列有应付固定资产1.207645百万元。因此这里的NWC是列明项目的代理，不能无条件称完整贸易营运资本；未来应付与现金购建的配对分类仍交成员二、三核对。本版没有只删一个开期余额来提高价值。\n\n末期再投资按当期利润增量配当期投入解释：2035净再投资约176.548445百万元；2036稳定期的增长再投资约180.079414百万元。两个数字属于不同年度。若研究采用提前投入支持下一期利润的解释，应重排完整路径，不能据约3.530969百万元差额就认定模型算错。'''
definitions10+='''\n\n当前基准新增ROIC20%仍是优势持续条件，工艺与采购案例未把它量化为永久回报。12%及接近8.5%必要回报的条件比较已在成员四核对单列出，区分仅改终值与末三年投入同步变化；尚未替换主模型。用户已确认以2026-11-12为目标估值日并保留期后跟踪，本版年末条件测算尚未接上该日资料及股东权利桥，因此不能直接拿85.09元与旧96.20元作高低估判断。'''
p=DEST/'第四轮/build.py';s=p.read_text(encoding='utf-8')
s=s.replace('11.25基线第四轮经刘翔宇独立审核通过。','11.25第四轮历史验收署名刘翔宇，实际执行明确为Codex审核Agent；该记录不等于学生亲自审核或本版最终人工批准。')
s=s.replace('11.25基线的原格、首年预测及DCF已经刘翔宇独立抽核并裁定通过。','11.25基线原格、首年预测及DCF有Codex审核Agent的独立抽核与通过记录，历史署名不扩展为刘翔宇本人或本会话用户对新版本的批准。')
for var,definition in [('ch9',definitions9),('ch10',definitions10)]:
 needle='for num,text in [(9,ch9),(10,ch10),(11,ch11)]:'
 insert=f"{var}={var}.split('\\n\\n',1)[0]+'\\n\\n'+{definition!r}+'\\n\\n'+{var}.split('\\n\\n',1)[1]\n"
 s=s.replace(needle,insert+needle,1)
write(p,s)
# Invalid inputs must not leave an apparently current yearly table on screen; formulas stay unchanged.
s=p.read_text(encoding='utf-8')
s=s.replace("请保持WACC大于g，且新增ROIC大于g。';return}","请保持WACC大于g，且新增ROIC大于g。';el('calctable').innerHTML='';return}")
write(p,s)
# The wrapper actually invokes the existing unified chain after changing its chapter/generator sources.
env=os.environ.copy();deps=ROOT/'.local/reader-deps'
sys.path.insert(0,str(deps))
env['PYTHONPATH']=str(deps)+(os.pathsep+env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
env['MPLCONFIGDIR']=str(ROOT/'.local/mplconfig-reader');env['PYTHONIOENCODING']='utf-8'
subprocess.run([sys.executable,'-X','utf8','-B',str(H/'rebuild.py')],check=True,env=env,cwd=DEST)
import mistune
route='''<div class="reader-route" aria-label="三步阅读路线"><a href="#ch07"><strong>① 护城河</strong><span>客户为何继续选择</span></a><a href="#ch06"><strong>② 利润到现金</strong><span>盈利留下多少现金</span></a><a href="#ch09"><strong>③ 预测与估值</strong><span>假设如何影响价值</span></a></div>'''
status='本版为成员四议题分支待审稿。成员二新增正文采用和长期回报主次待选择；成员三新交付尚未定位。研究参数与最终批准未代填。人工意见原文在本地保留，分享版仅说明适用范围。'
intro='先沿“客户选择—利润与现金—预测和估值”阅读。正文保留证据与反方，数据和公式可以继续回查。估值为2025年末财务及股本条件下的回顾性测算，年报2026-04-10可得；编辑版本日为2026-11-29，尚未接入当前行情。'
t=(DEST/'index.html').read_text(encoding='utf-8')
head='<header><p class="edition">Version4 · 2026-11-29 · 本地待审</p><h1>一张加工图，怎样成为利润、现金与价值</h1>'+route+'<p>'+intro+'</p><p class="review-scope">本版澄清审核身份、周转与再投资读法；模型未改。成员二采用和长期回报主次待选择，成员三新交付待定位。</p><details class="version-note"><summary>实际确认与待选方案</summary><p>'+status+'</p><p><a href="协作深化/成员四/问题处置表Version4.md#human">确认范围与待审状态</a> · <a href="协作深化/成员四/对应成员核对单Version4.md#D1">D1 历史解释采用深度</a> · <a href="协作深化/成员四/对应成员核对单Version4.md#D2">D2 长期回报的主次</a></p></details><p><a href="../'+REPORT.name+'">同版Markdown</a> · <a href="READMEVersion4.md">离线阅读说明</a> · <a href="协作深化/成员四/问题处置表Version4.md">问题处置与验收</a></p></header>'
head=head.replace('同版Markdown</a>','同版Markdown</a> · <a href="审阅入口Version4.html">待审选择与实际确认</a>')
t=re.sub(r'<header>.*?</header>',lambda m:head,t,count=1,flags=re.S)
notes={
 'case':('情景','每个情景同时包含增长、毛利、费用、周转及风险条件；不是概率区间。'),
 'wacc':('必要回报率WACC（%）','提高必要回报率会降低同一现金流的现值；这里不是实时市场测量值。'),
 'growth':('稳定期增长g（%）','改变显性期退坡及稳定期增长，同时改变所需再投资；不是只放大终值。'),
 'margin':('组内毛利偏移（百分点）','各场景毛利率平移；输入−1表示80%变79%，不表示降低1%。'),
 'days':('应收延迟（天）','在情景年末应收余额折算天数上增加天数，增加占款并改变现金流。'),
 'cap':('前段购建倍率','放大前段购建，后段逐步接续既定新增回报规则；不永久乘所有年份。')}
for ident,(label,note) in notes.items():
 pattern=r'<label>[^<]*(<(?:input|select) id="'+ident+r'".*?(?:</select>|>))</label>'
 def control(m):
  inner=m[1].replace('id="'+ident+'"','id="'+ident+'" aria-describedby="help-'+ident+'"')
  return '<label><span>'+label+'</span>'+inner+'<small id="help-'+ident+'">'+note+'</small></label>'
 t,n=re.subn(pattern,control,t,count=1,flags=re.S)
 assert n==1,('control',ident)
questions={
 'process':('加工流程怎样协同？','设备加工及控制职责','不适用；机制示意','E01/E02、M1-01/02/11'),
 'contract':('订单、收入与现金何时发生？','合同客户与交付责任','不适用；时点示意','E02–E04/E15、M1-02/03/15'),
 'structure2024':('当年收入和毛利分别由谁贡献？','集团主营四场景','分别为当年主营收入、主营毛利合计','E05；B04'),
 'structure2025':('当年收入和毛利分别由谁贡献？','集团主营四场景','分别为当年主营收入、主营毛利合计','E05；B04'),
 'history':('压力期与恢复期的盈利、现金方向如何？','集团合并历史','不适用；各年流量，非固定主体范围','E07；B01/B02'),
 'margin':('组合和组内变化怎样改变毛利率？','集团主营四场景','主营收入；贡献单位为百分点，非毛利金额','E11；B04中点法'),
 'cash2022':('2022现金改善来自哪些同比变化？','集团合并现金','同比调节贡献；存货柱约1.12亿元，不是当期0.16亿元','E13；B09'),
 'cash2025':('2025利润增长为何未等额转成现金？','集团合并现金','同比调节贡献，直接法与间接法不叠加','E13；B09'),
 'liability':('合同负债里的折扣和货款有何区别？','集团合并年末负债','折扣占余额与占增量分母不同，不是订单现金增长','E15；L213'),
 'moat':('复用怎样走向利润和现金？','客户选择至柏楚经营回报','不适用；可检验机制，不证明因果已识别','M1-04/07/09/18'),
 'cashsurplus':('简化现金余量的增量来自哪里？','集团合并历史现金','CFO减购建；不是预测FCFF，也不再扣一次营运资本','E13/E14；现金桥独立复算'),
 'memberoriginal':('成员一原图提出什么续购机制？','成员一原始机制图','不适用；原图保留，不能当量化续购率','成员一原SVG；M1-01–04/09/10'),
 'forecast':('增长经过费用和投入后留下多少现金？','集团合并条件预测','预测流量；不是实际业绩或概率区间','第四轮逐年模型.csv、模型.json'),
 'fcff':('首年经营利润怎样接到企业现金？','2026基准条件预测','NOPAT＋折旧−现金购建−ΔNWC；非历史CFO','第四轮逐年模型.csv、model.py/run'),
 'equity':('经营价值怎样接到归母普通股？','2025年末资产与股本条件','集团经营价值加非经营资产、减融资及少数权益','第四轮股权桥来源.csv'),
 'sensitivity':('必要回报与长期增长怎样改变价值？','基准条件估值','元/股；两个参数共同影响经营现金与终值','第四轮折现与增长敏感性.csv'),
 'relative':('不同估值方法为何给出不同条件值？','同一财务和股本条件','前瞻PE用完整归母利润，DCF用经营现金；非市场带','第四轮条件倍数.csv、倍数条件价格.csv')}
meta=json.loads((DEST/'第三轮/图表映射.json').read_text(encoding='utf-8'))
extra={'forecast':('2026–2035','人民币百万元'),'fcff':('2026基准','人民币百万元'),'equity':('2025年末条件价值','人民币百万元'),'sensitivity':('2025年末条件估值','元/股'),'relative':('2025财务及2026预测条件','元/股')}
audit_rows=[]
raw_md=REPORT.read_text(encoding='utf-8')
image_stems=[Path(unquote(url)).stem for url in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',raw_md)]
image_stems=['memberoriginal' if name=='护城河因果图' else name for name in image_stems]
for key,(question,entity,denom,source) in questions.items():
 m=meta.get(key,{})
 period=m.get('period',extra.get(key,('不适用',''))[0]);unit=m.get('unit',extra.get(key,('','不适用'))[1])
 explanation=f'本图回答：{question} 对象：{entity}；期间：{period}；单位：{unit}。分母/读法：{denom}。来源：{source}。'
 audit_rows.append(dict(key=key,figure_number=image_stems.index(key)+1,question=question,entity=entity,period=period,unit=unit,denominator=denom,source=source))
 if key in meta:
  pattern=r'(<figure data-chart="'+key+r'".*?<figcaption>)(.*?)(</figcaption>)'
  t,n=re.subn(pattern,lambda q:q[1]+q[2]+'<div class="figure-reading">'+html.escape(explanation)+'</div>'+q[3],t,count=1,flags=re.S)
 else:
  pattern=r'<p><div class="plot">(<img[^>]+src="[^"]*/charts/'+key+r'\.png"[^>]*>)</div></p>\s*<p><em>.*?</em></p>'
  t,n=re.subn(pattern,lambda q:'<figure data-reader-chart="'+key+'"><div class="plot">'+q[1]+'</div><figcaption>'+html.escape(explanation)+'</figcaption></figure>',t,count=1)
 assert n==1,('figure',key,n)
t=t.replace('</style>','''
.reader-route{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:20px 0}.reader-route a{display:flex;flex-direction:column;gap:3px;padding:16px 12px;border:1px solid #bbd7c8;border-radius:18px;background:#fff;text-decoration:none}.reader-route span{font-size:13px;color:#506e63}.edition{font-size:14px}.version-note{font-size:14px}.citation{margin-inline-end:.35em}.chapter a+a{margin-inline-start:.25em}.controls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.controls label{display:flex;flex-direction:column;max-width:none;gap:7px}.controls small{font-size:13px;line-height:1.65;color:#526b62}.controls input,.controls select{max-width:none;width:100%}.figure-reading{margin-top:8px;text-align:left;line-height:1.7}figcaption{text-align:center}h1,h2,h3{font-family:Arial,SimHei;font-weight:400}@media(max-width:850px){.controls{grid-template-columns:1fr}.reader-route{gap:6px}.reader-route a{padding:11px 7px}.reader-route strong{font-size:14px}.reader-route span{font-size:12px}header h1{font-size:26px}html{scroll-padding-top:75px}.reader-route a:focus-visible{outline:3px solid #317a62}}@media print{.reader-route,.controls{display:none}}
</style>''',1)
t=t.replace('<title>'+NAME+'</title>','<title>柏楚电子阅读整合Version4｜本地待审</title>').replace('&amp;amp;','&amp;')
write(DEST/'indexVersion4.html',t)
write(DEST/'index.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=indexVersion4.html"><title>打开Version4</title><a href="indexVersion4.html">打开本地待审Version4</a></html>')
# Markdown and HTML share the same edited chapter sources; add the same reader metadata to Markdown.
md=REPORT.read_text(encoding='utf-8')
md=md.replace(NAME+'/index.html',NAME+'/indexVersion4.html')
md=re.sub(r'^署名 刘翔宇.*$', '项目原署名：刘翔宇。本轮成员四阅读整合：Codex Agent，待李辉阳及团队审阅。',md,count=1,flags=re.M)
md=re.sub(r'^11\.26新版.*$', 'Version4 · 编辑日期2026-11-29 · 本地待审；原研究基线与模型条件日期分列保留。',md,count=1,flags=re.M)
md=re.sub(r'^执行为成员四Codex实施Agent.*$',status,md,count=1,flags=re.M)
md=re.sub(r'阅读目录：[^\n]*','',md,count=1)
titles=re.findall(r'^## (.+)$',md,re.M)[:11]
for i,title in enumerate(titles,1):md=md.replace('## '+title,'<a id="ch'+str(i).zfill(2)+'"></a>\n\n## '+title,1)
reader='\n\n## 阅读路线\n\n'+intro+'\n\n[① 护城河](#ch07) → [② 利润到现金](#ch06) → [③ 预测与估值](#ch09) · [估值结果与条件](#ch10)\n\n'
pos=md.index('<a id="ch01">');md=md[:pos]+reader+md[pos:]
for row in audit_rows:
 fig_number=row['figure_number']
 key=row['key'];pattern=r'(!\[[^\]]*\]\([^\n)]*(?:/'+re.escape(key)+r'\.(?:png|svg)|/'+('护城河因果图' if key=='memberoriginal' else '__never__')+r'\.svg)\))(?:\n\n\*[^*\n]+\*)?'
 desc='\n\n<div align="center">图 '+str(fig_number)+'　'+row['question']+'</div>\n\n*对象：'+row['entity']+'；期间：'+row['period']+'；单位：'+row['unit']+'。分母/读法：'+row['denominator']+'。来源：'+row['source']+'。*'
 md,n=re.subn(pattern,lambda q:q[1]+desc,md,count=1)
 assert n==1,('markdown figure',key)
write(REPORT,md)
jwrite(AUDIT/'逐图核对Version4.json',sorted(audit_rows,key=lambda r:r['figure_number']))
audit=json.loads((BASE/'协作深化/11.26整合/成员3核对/复核结果.json').read_text(encoding='utf-8'))
model_checks=[]
for row in audit['model_files']:
 old=BASE/'第四轮'/row['file'];new=DEST/'第四轮'/row['file']
 assert sha(old)==sha(new)==row['sha256'],row['file']
 model_checks.append(dict(file=row['file'],sha256=sha(new),unchanged=True))
jwrite(AUDIT/'模型一致性Version4.json',model_checks)
for name in ['问题处置表Version4.md','对应成员核对单Version4.md']:
 shutil.copy2(HERE/name,AUDIT/name)
compare=(HERE/'修改前后对照Version4.md').read_text(encoding='utf-8').replace('../../../../../报告留存处/'+NAME+'/','../../')
write(AUDIT/'修改前后对照Version4.md',compare)
for name in ['定向补证与条件复算Version4.json','条件比较复验Version4.json']:
 shutil.copy2(HERE/name,AUDIT/name)
if not (AUDIT/'实际验收Version4.json').exists():jwrite(AUDIT/'实际验收Version4.json',{'status':'pending actual verification','human_confirmation':False})
# The reader page renders the same issue/choice sources, rather than maintaining another ledger.
render=mistune.create_markdown(escape=False,plugins=['table'])
choice_html=render((HERE/'对应成员核对单Version4.md').read_text(encoding='utf-8'))
issue_html=render((HERE/'问题处置表Version4.md').read_text(encoding='utf-8'))
def review_links(s):
 def link(m):
  target=m[1]
  if target.startswith(('#','http:','https:','mailto:')):return m[0]
  return 'href="协作深化/成员四/'+target+'"'
 s=re.sub(r'href="([^"]+)"',link,s)
 def card(m):
  source=m[0];headers=re.findall(r'<th[^>]*>(.*?)</th>',source,re.S)
  def row(r):
   idx=iter(headers)
   return re.sub(r'<td([^>]*)>',lambda q:'<td data-label="'+html.escape(re.sub('<[^>]+>','',next(idx,'')),quote=True)+'"'+q[1]+'>',r[0])
  return re.sub(r'<tr>\s*<td.*?</tr>',row,source,flags=re.S)
 return re.sub(r'<table>.*?</table>',card,s,flags=re.S)
review_css='''body{margin:0;background:#eef7f3;color:#183b3f;font:16px/1.85 Arial,"Microsoft YaHei",sans-serif}main{max-width:1120px;margin:auto;padding:30px 20px}h1,h2,h3{font-family:Arial,SimHei,sans-serif;font-weight:400;line-height:1.5}h1{font-size:30px}h2{font-size:24px;margin-top:40px}a{color:#087a79}header,section,details{background:white;border:1px solid #cfe2d8;border-radius:22px;padding:24px;margin:18px 0}summary{cursor:pointer}nav{display:flex;flex-wrap:wrap;gap:12px}nav a{border:1px solid #cfe2d8;border-radius:12px;padding:8px 14px;text-decoration:none}table{width:100%;border-collapse:collapse;font-size:15px}th,td{padding:12px;border-bottom:1px solid #dce8e1;text-align:left;vertical-align:top;overflow-wrap:anywhere}th{background:#eef7f3}code{overflow-wrap:anywhere}p{overflow-wrap:anywhere}ul{padding-left:24px}@media(max-width:600px){main{padding:14px 10px}header,section,details{padding:18px 14px}h1{font-size:25px}h2{font-size:22px}table,tbody{display:block}thead{display:none}tr{display:block;border:1px solid #dce8e1;border-radius:14px;margin:12px 0;padding:12px}td{display:block;border:0;padding:6px 0}td::before{content:attr(data-label);display:block;font-weight:600;font-size:13px;color:#50736d}nav{gap:8px}nav a{padding:6px 10px}}'''
write(DEST/'审阅入口Version4.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>成员四待审选择与实际确认 Version4</title><style>'+review_css+'</style><main><header><p>Version4 · 2026-11-29 · 本地待审</p><h1>先看修正，再作两项选择</h1><p>审核身份、周转读法、末年与稳定期投入、候选上传状态已澄清。主模型未变。真实意见按原范围补记，未补写最终批准。</p><nav><a href="#D1">D1 历史解释怎么用</a><a href="#D2">D2 长期回报怎么看</a><a href="indexVersion4.html">返回报告</a><a href="协作深化/成员四/问题处置表Version4.md#human">确认范围与待审状态</a></nav></header><section>'+review_links(choice_html)+'</section><details><summary>展开逐项处置与真实人工意见</summary>'+review_links(issue_html)+'</details></main></html>')
diff=''.join(difflib.unified_diff((BASE.parent/'柏楚电子证券投资分析报告11.26新版.md').read_text(encoding='utf-8').splitlines(True),md.splitlines(True),fromfile='11.26原稿',tofile='Version4待审稿'))
write(AUDIT/'修改前后Version4.diff',diff)
write(DEST/'READMEVersion4.md',f'''# 柏楚电子阅读整合Version4

[同版HTML](indexVersion4.html) · [Markdown](../{REPORT.name}) · [问题处置](协作深化/成员四/问题处置表Version4.md) · [待审选择与实际确认](审阅入口Version4.html)

离线分发文件为`{NAME}_离线包Version4.zip`。请完整解压，打开图册目录中的indexVersion4.html；解压副本包含报告、图件、原件和交互，ZIP自身不嵌套进副本。页面的阅读说明在工作树和独立解压副本中均可打开。

{status}

{intro}

本版由版本化包装入口先修改第三轮章节及第四轮说明源，再实际调用原11.26统一构建链，最后生成阅读层及完整ZIP。旧报告、旧图册和历史审核原文未覆盖。19个模型、计算器及数值文件保持原字节；阅读注释没有改变公式。重建入口位于仓库docs/collaboration/members/lihuiyang/member4_readerVersion4/rebuildVersion4.py。使用本机Python，依赖PyMuPDF1.26.6、Matplotlib3.10.7、mistune3.1.4。
''')
# Preserve the entry's source for inspection; execute the repository entry documented above.
shutil.copy2(Path(__file__),AUDIT/'rebuildVersion4.py')
receipt=dict(base_commit='0bf17e2075ce700edf698cfcad60d4274a1a42fa',member3_new_delivery='not located; not adopted',report=str(REPORT.relative_to(ROOT)),html=str((DEST/'indexVersion4.html').relative_to(ROOT)),model_files=model_checks,editable_outputs={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [REPORT,DEST/'indexVersion4.html',*[DEST/x for x in scripts],*list((DEST/'第三轮/chapters').glob('*.md'))]})
jwrite(marker,receipt)
jwrite(AUDIT/'构建回执Version4.json',receipt)
print(json.dumps(dict(report=REPORT.name,figures=len(audit_rows),unchanged_model_files=len(model_checks)),ensure_ascii=False))

subprocess.run([sys.executable,str(HERE/'exportVersion4.py')],check=True,env=env)
