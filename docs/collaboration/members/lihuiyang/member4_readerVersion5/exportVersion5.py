"""Integrate adopted member-two chapters and separately identified member-three candidate."""
from pathlib import Path
from urllib.parse import unquote,urlsplit,quote
import sys,os,json,re,csv,shutil,hashlib,subprocess,zipfile,html
from urllib.request import urlopen,Request
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.local/reader-deps'))
import mistune
NAME='柏楚电子证券投资图册11.26新版Version5';OLD_NAME='柏楚电子证券投资图册11.26新版';REPORT_NAME='柏楚电子证券投资分析报告11.26新版Version5.md'
SRC=ROOT/'.local/member4-v5-build/报告留存处'/NAME;DEST=ROOT/'报告留存处'/NAME;DEST.mkdir(parents=True,exist_ok=True)
AUDIT=DEST/'协作深化/成员四';AUDIT.mkdir(parents=True,exist_ok=True)
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(re.sub(r'[ \t]+\n','\n',s).rstrip()+'\n',encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
work=ROOT/'.local/member4-v5-build/member3-work';shutil.copytree(HERE/'候选模型源',work,dirs_exist_ok=True)
original_inputs=json.loads((work/'模型与底表/inputs.json').read_text(encoding='utf-8'))
for source in original_inputs['sources'].values():
 if 'path_in_package' not in source:continue
 target=work/'模型与底表'/source['path_in_package'];cache=ROOT/'.local/member3-source-cache'/(source['sha256']+'.pdf')
 if not target.exists():
  if not cache.exists():
   cache.parent.mkdir(parents=True,exist_ok=True)
   with urlopen(Request(source['url'],headers={'User-Agent':'Mozilla/5.0'}),timeout=40) as response:data=response.read()
   assert hashlib.sha256(data).hexdigest()==source['sha256'],'source fingerprint changed'
   cache.write_bytes(data)
  target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(cache,target)
 assert sha(target)==source['sha256']
env=os.environ.copy();env['PYTHONUTF8']='1';env['PYTHONIOENCODING']='utf-8'
subprocess.run([sys.executable,'-X','utf8','-B',str(work/'重建.py')],cwd=work,env=env,check=True)
M=json.loads((work/'模型与底表/模型.json').read_text(encoding='utf-8'));inp=json.loads((work/'模型与底表/inputs.json').read_text(encoding='utf-8'))
for p in work.rglob('*'):
 if p.is_file() and p.suffix in ['.md','.html','.json','.csv','.py','.png','.svg'] and p.name not in ['独立复算.json','旧文件指纹.json']:
  q=DEST/'候选模型'/p.relative_to(work);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
for directory in ['第三轮/charts']:
 for p in (SRC/directory).glob('*'):
  if p.suffix in ['.png','.svg']:
   q=DEST/directory/p.name;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,q)
for rel in ['第一轮/清洗底表.csv','第三轮/图表取数.csv','第三轮/原格索引.csv','第三轮/图表映射.json','第三轮/主张来源映射.csv','第三轮/合同负债补充原格.csv','协作深化/成员一/护城河因果图.svg','协作深化/11.26整合/逐条采用表.md','协作深化/11.26整合/八篇文章采用表.md']:
 q=DEST/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(SRC/rel,q)
for a,b in [('图8-1_企业现金路径.png','图9-1_企业现金路径.png'),('图8-2_价值与价格.png','图10-1_价值与价格.png')]:
 q=DEST/'图表'/b;q.parent.mkdir(exist_ok=True);shutil.copy2(HERE/'候选模型源/图表'/a,q)
for name in ['问题处置表Version5.md','新旧模型差异Version5.md','新模型待选事项Version5.md','采用与章节映射Version5.md','成员三接收Version5.json','独立核验与版本桥Version5.json','稳定条件比较Version5.json','交付检查Version5.md','独立审阅问题Version5.md','修正与复验Version5.md']:
 shutil.copy2(HERE/name,AUDIT/name)
shutil.copy2(HERE/'calculatorVersion5.js',DEST/'calculatorVersion5.js')
raw=(SRC/'indexVersion5.html').read_text(encoding='utf-8');oldmd=(SRC.parent/REPORT_NAME).read_text(encoding='utf-8')
sections=[];mdchap=[]
for n in range(1,9):
 match=re.search(r'<section[^>]*id="ch'+f'{n:02}'+r'"[^>]*>(.*?)</section>',raw,re.S);assert match,n
 content=re.sub(r'(<table\b[^>]*>.*?</table>)',r'<div class="table-scroll">\1</div>',match[1],flags=re.S)
 sections.append('<section class="chapter" id="ch'+f'{n:02}'+'">'+content+'</section>')
 match=re.search(r'<a id="ch'+f'{n:02}'+r'"></a>(.*?)(?=<a id="ch\d{2}"></a>)',oldmd,re.S);assert match,n;mdchap.append(match[1].strip())
render=mistune.create_markdown(escape=False,plugins=['table'])
text=(work/'第08章_替换稿.md').read_text(encoding='utf-8');parts=re.split(r'^## 8\.([1-6])[^\n]*\n',text,flags=re.M);intro=parts[0].split('\n',1)[1].strip();body={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
sources=body[6].split('### 本章主要来源',1)[1];body[6]=body[6].split('### 本章主要来源',1)[0]
img1=re.search(r'!\[图8-1.*?\n\n图8-1[^\n]*',body[5],re.S)[0];body[5]=body[5].replace(img1,'')
terms='折旧摊销（D&A）是本候选费用与现金桥中的非现金项目。本文核心EBIT为剥离其他及金融收益后的经营利润。本候选的税后经营利润（NOPAT）包含经常经营支持，核心EBIT仍排除金融与支持。企业自由现金流（FCFF）扣除资本、租赁资源及经营余额增加；必要经营现金的未来增量也扣一次。必要回报率（WACC）用于经营现金折现，稳定增长率g同时约束末年与稳定期再投资。它们均不等于已被本人批准的永久经济事实。'
chap9='# 预测候选：历史如何进入现金\n\n**按N1-C暂不指定新主模型。以下完整呈现成员三候选，不以旧D2-A批准新稳定组。**\n\n'+intro+'\n\n'+terms+'\n\n## 历史与2026起点\n\n'+body[1]+'\n\n## 企业现金桥\n\n'+body[2]+'\n\n'+img1
chap10='# 估值候选：投入、终值与同日权利\n\n## 过渡与稳定期\n\n'+body[3]+'\n\n## 经营价值到普通股\n\n'+body[4]+'\n\n## 经营情景与价格要求\n\n'+body[5]
chap11='# 候选判断、倍数与反方跟踪\n\n**本章为成员三研究建议的候选展示，不是已指定主模型下的最终报告裁定。**\n\n'+body[6]
maps={1:'9-1',2:'9-2',3:'10-1',4:'10-2',5:'10-3',6:'11-1'}
def new_chapter(s):
 for a,b in maps.items():s=s.replace('表8-'+str(a),'表'+b)
 s=s.replace('图8-1','图9-1').replace('图8-2','图10-1').replace('](图表/图9-1_',']('+NAME+'/图表/图9-1_').replace('](图表/图10-1_',']('+NAME+'/图表/图10-1_')
 s=re.sub(r'\[(S\d+)\](?!\()',r'[\1](#\1)',s)
 return s.replace('本章','本候选').replace('已审2025财务基线','2025财务基线').strip()
chapters=[new_chapter(s) for s in [chap9,chap10,chap11]]
for n,s in enumerate(chapters,9):
 block=render(s.replace(']('+NAME+'/',']('))
 block=re.sub(r'<p><strong>(表[^<]+)</strong>(.*?)</p>',r'<p class="table-caption"><strong>\1</strong>\2</p>',block,flags=re.S)
 block=re.sub(r'<table>(.*?)</table>',r'<div class="table-scroll"><table>\1</table></div>',block,flags=re.S)
 block=re.sub(r'<p><img src="([^"]+)" alt="([^"]*)"\s*/?></p>\s*<p>(图[^<]*.*?)</p>',r'<figure><div class="plot"><a href="\1"><img src="\1" alt="\2"></a></div><figcaption>\3</figcaption></figure>',block,flags=re.S)
 sections.append('<section class="chapter" id="ch'+f'{n:02}'+'">'+block+'</section>')
base=M['scenarios']['base'];cc=base['dcf']['capital_cost'];br=M['asof_bridge'];ba={k:v['value'] for k,v in inp['bridge_assumptions'].items()}
profile=dict(identity='member-three local candidate; N1-C: no new primary model designated',date='2026-11-12',shares=float(inp['shares'])/1e6,rf=float(cc['rf']),vol=float(ba['employee_volatility']),dividendYield=float(ba['employee_dividend_yield']),employee=inp['employee_claims'],wacc=float(cc['wacc']),g=.02,nonopBeforeNci=sum(float(br[k]) for k in ['liquid_pool_cutoff','illiquid_financial_value_proxy','nonoperating_other_ar_value_proxy'])-sum(float(br[k]) for k in ['minimum_operating_cash','short_debt_cutoff','lease_debt_cutoff','financial_endorsement_proxy']),cases={})
for key,s in M['scenarios'].items():profile['cases'][key]=dict(label=s['label'],expected=float(s['equity_bridge']['per_share']),nci=float(s['equity_bridge']['nci_value_proxy']),nopat2036=float(s['dcf']['transition'][-1]['nopat']),derivedReturn=float(s['valuation_cash']['stable_first']['new_return']),cash=[dict(year=r['year'],fcff=float(r['dcf_fcff']),time=float(r['t_years'])) for r in s['valuation_cash']['cash_schedule']])
write(DEST/'readerModelVersion5.json',json.dumps(profile,ensure_ascii=False,indent=2))
controls='''<section class="chapter" id="candidate-calculator"><h1>成员三候选：局部条件复算</h1><p>按N1-C暂不指定新主模型。本工具只复算成员三候选；旧20%计算器保留在历史Version4，不在这里调用。正文与两图为冻结候选，调整只更新本工具的现金表和数值。</p><div class="controls5"><label>经营情景<select id="case5"><option value="base">成员三基准候选</option><option value="stress">成员三压力候选</option><option value="improve">成员三改善候选</option></select><small>切换完整经营及投入路径，无概率含义。</small></label><label>经营必要回报率WACC（%）<input id="wacc5" type="number" step="0.05" value="8.432625095"><small>改变经营现金折现；少数权益资本化假设固定，员工权利随价值重估。不是实时市场测量。</small></label><label>稳定名义增长g（%）<input id="growth5" type="number" step="0.25" value="2"><small>末年支持稳定首年增长的投入与终值同步重算；显性期其余经营路径固定。</small></label><label>新增回报处理<select id="return5"><option value="derived">保留所选候选推导回报</option><option value="wacc">新增回报降至WACC诊断</option></select><small>诊断保留存量利润、增加末年及稳定期投入；不等于完整压力情景，也不是新基准。</small></label></div><button id="reset5">恢复成员三候选</button><p id="result5" role="status"></p><div class="table-scroll"><table><thead><tr><th>期间</th><th>估值FCFF（百万元）</th><th>现值（百万元）</th></tr></thead><tbody id="years5"></tbody></table></div><p>2026行为收盘后49天，其他行是完整年度；2037只进入终值，不重复加现值。</p></section>'''
source_blocks=[]
for ident in ['sources','m1-evidence']:
 match=re.search(r'<section[^>]*id="'+ident+r'"[^>]*>.*?</section>',raw,re.S)
 if match:
  source_block=match[0].replace('原件以当前本地路径打开。','原件链接指向公开披露或固定历史版本，需要联网；底表及索引可离线读取。').replace('当前Fact绑定','11.26历史Fact记录').replace('11.26实际验收','当前实际确认范围')
  source_blocks.append(source_block)
sources=re.sub(r'\[(S\d+)\]',r'<a id="\1"></a>[\1]',sources)
source_blocks.append('<section class="chapter" id="candidate-sources"><h1>候选来源与口径</h1>'+render(sources)+'<p><a href="候选模型/第08章_口径与假设.md">现金、权利、支持与资本成本附录</a> · <a href="候选模型/模型与底表/02_证据与原件定位.csv">原件定位、公开日与指纹</a></p></section>')
style=re.search(r'<style>(.*?)</style>',raw,re.S)[1]
style+=''' .controls5{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.controls5 label{display:flex;flex-direction:column;gap:6px}.controls5 input,.controls5 select{width:100%;min-width:0}.controls5 small{font-size:13px;color:#526b62}.table-caption,figcaption{text-align:center}.candidate-note{border-left:4px solid #d4a765;padding:12px;background:#fff8e7}#result5{padding:18px;border-radius:18px;background:#e0efe7}.chapter a{overflow-wrap:anywhere} @media(max-width:850px){.controls5{grid-template-columns:1fr}#ch09 figure img,#ch10 figure img{min-width:0}.reader-route strong{font-size:13px}}'''
style+=' .chapter{overflow-wrap:anywhere}.table-scroll{max-width:100%;min-width:0}'
titles=[re.search(r'<h1>(.*?)</h1>',s,re.S)[1] for s in sections]
nav=''.join('<a href="#ch'+f'{i:02}'+'">'+re.sub('<[^>]*>','',t)+'</a>' for i,t in enumerate(titles,1))
header='<header><p>Version5 · 2026-11-30 · 成员四整合待团队审核</p><h1>从加工优势，到历史现金与候选估值</h1><div class="reader-route"><a href="#ch07"><strong>护城河</strong><span>客户为什么选择</span></a><a href="#ch06"><strong>利润与现金</strong><span>完整历史解释</span></a><a href="#ch09"><strong>预测候选</strong><span>现金、权利与反方</span></a></div><p class="candidate-note">D1-B：成员二四章完整整合。旧D2-A：20%仅留旧模型。N1-C：暂不指定新主模型，完整展示成员三本地候选与对照。</p><p>11.12候选压力／基准／改善为28.41／48.26／62.10元；不是已批准目标价。旧85.09仅在独立版本比较中出现，不进入当前候选计算器。</p><p><a href="../'+REPORT_NAME+'">同版Markdown</a> · <a href="审阅入口Version5.html">确认、映射与模型对照</a> · <a href="READMEVersion5.md">离线阅读说明</a></p></header>'
script='''const P=JSON.parse(document.getElementById('profile5').textContent),E=id=>document.getElementById(id);function run5(){try{const z=CandidateVersion5.calculate(P,E('case5').value,Number(E('wacc5').value)/100,Number(E('growth5').value)/100,E('return5').value);E('result5').textContent=(z.mode==='wacc'?'新增回报趋同诊断':'成员三'+P.cases[E('case5').value].label+'候选')+'：'+z.price.toFixed(2)+' 元/股；经营价值 '+z.ev.toFixed(2)+' 百万元；新增回报 '+(z.return*100).toFixed(2)+'%。未指定新主模型。';E('years5').innerHTML=z.rows.map(r=>'<tr><td>'+r.year+(r.year===2026?'剩余49天':'')+'</td><td>'+r.cash.toFixed(2)+'</td><td>'+r.pv.toFixed(2)+'</td></tr>').join('');}catch(e){E('result5').textContent=e.message;E('years5').innerHTML='';}}['case5','wacc5','growth5','return5'].forEach(k=>E(k).addEventListener('input',run5));E('reset5').onclick=()=>{E('case5').value='base';E('wacc5').value=String(P.wacc*100);E('growth5').value='2';E('return5').value='derived';run5();};document.querySelectorAll('button[data-select]').forEach(b=>b.onclick=()=>{const holder=b.closest('.switcher');holder.querySelectorAll('figure[data-chart]').forEach(f=>f.hidden=f.dataset.chart!==b.dataset.select);holder.querySelectorAll('button[data-select]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));});const query=document.getElementById('query');if(query)query.oninput=()=>document.querySelectorAll('#raw-data tbody tr').forEach(r=>r.hidden=!r.textContent.includes(query.value));run5();'''
header+='<p class="version-note">手机阅读：宽表和历史图可左右滑动；两张预测图可点开查看大图。</p>'
page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>柏楚电子整合Version5｜候选展示</title><style>'+style+'</style><aside><div class="brand">柏楚电子 · 整合研究</div><nav>'+nav+'</nav></aside><main>'+header+''.join(sections)+controls+''.join(source_blocks)+'</main><script type="application/json" id="profile5">'+json.dumps(profile,ensure_ascii=False)+'</script><script src="calculatorVersion5.js"></script><script>'+script+'</script></html>'
# Resolve active links without copying raw PDFs or private/historical runtime records.
def link(url,relative):
 u=urlsplit(unquote(url))
 if u.scheme or not u.path:return url
 target=(DEST/relative).parent/u.path
 if target.is_file() or target.resolve()==(DEST.parent/REPORT_NAME).resolve() or target.name in ['indexVersion5.html','审阅入口Version5.html','READMEVersion5.md']:return url
 full=(SRC/relative).parent/u.path
 try:rel=full.resolve().relative_to(SRC.resolve()).as_posix()
 except ValueError:rel=u.path.replace(NAME,OLD_NAME).lstrip('../')
 else:rel='报告留存处/'+OLD_NAME+'/'+rel
 if not rel.startswith('报告留存处/'):rel='报告留存处/'+rel
 if any(x in u.path for x in ['会话','签署','验收记录','方法与写作检查']):return os.path.relpath(AUDIT/'问题处置表Version5.md',(DEST/relative).parent).replace('\\','/')+'#human'
 mat=re.match(r'(\d{4}-\d{2}-\d{2})_.*_(\d+)\.pdf$',Path(u.path).name,re.I)
 if mat:baseurl='https://static.cninfo.com.cn/finalpage/'+mat[1]+'/'+mat[2]+'.PDF'
 else:baseurl='https://github.com/Loyyed/Investment-Studies-Assistance-Project-Yw-DDL-2026.12.2/blob/0bf17e2075ce700edf698cfcad60d4274a1a42fa/'+quote(rel,safe='/')
 return baseurl+('#'+u.fragment if u.fragment else '')
def html_links(s,relative):return re.sub(r'(href|src|srcset)="([^"]+)"',lambda m:m[1]+'="'+link(m[2],relative)+'"'+(' data-requires-network="true"' if m[1]=='href' and link(m[2],relative).startswith('http') else ''),s)
write(DEST/'indexVersion5.html',re.sub(r'[ \t]+\n','\n',html_links(page,'indexVersion5.html')))
old_audit=json.loads((SRC/'协作深化/成员四/逐图核对Version5.json').read_text(encoding='utf-8'))
figure_audit=[r for r in old_audit if r['key']=='memberoriginal' or any('/'+r['key']+'.'+ext in ''.join(sections[:8]) for ext in ['png','svg'])]
for r in figure_audit:r['status']='historical or mechanism; units and denominator retained'
figure_audit.extend([
 dict(key='candidate-cash',figure_number='9-1',question='同一项目支付安排下，三条经营路径怎样转为可用现金？',entity='集团经营资产，非归母分红',period='2027—2036显性完整年度及2037稳定首年；不连2026短期间',unit='人民币百万元',denominator='年度FCFF，无概率含义；2037只进终值',source='候选模型/模型与底表/企业现金及折现.csv；模型.json valuation_cash',status='candidate; not historical CFO'),
 dict(key='candidate-value',figure_number='10-1',question='同日同权普通股候选价值与价格相差多少？',entity='普通股股东，已扣少数/员工等候选权利',period='2026-11-12上海收盘条件',unit='人民币元/股',denominator='405,984,426股；96.20为未复权含权价格',source='候选模型/模型与底表/三情景估值.csv；股份及分红公告',status='candidate; neither price forecast nor probability range')])
assert len(figure_audit)==14
write(AUDIT/'逐图核对Version5.json',json.dumps(figure_audit,ensure_ascii=False,indent=2))
write(DEST/'index.html','<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=indexVersion5.html"><a href="indexVersion5.html">打开Version5</a>')
report='# 柏楚电子证券投资分析报告Version5\n\n版本日2026-11-30；D1-B已采用，旧D2-A范围保留，N1-C暂不指定新主模型。成员三候选来自用户提供的本地交付包，原话确认和原件载荷本地保留；并非最终批准。\n\n[交互图册]('+NAME+'/indexVersion5.html) · [审阅及模型对照]('+NAME+'/审阅入口Version5.html)\n\n'
for n,s in enumerate(mdchap+chapters,1):
 if n>=9:s=re.sub(r'^(#{1,5}) ',r'#\1 ',s,flags=re.M)
 report+='<a id="ch'+f'{n:02}'+'"></a>\n\n'+s+'\n\n'
report+='## 新候选主要来源\n\n'+sources+'\n\n[新旧模型差异与价值桥]('+NAME+'/协作深化/成员四/新旧模型差异Version5.md)\n'
legacy_sources=oldmd.split('## 依据与来源',1)[1].split('第四轮输入原格',1)[0].strip().replace('沿已审第二轮材料','沿历史第二轮材料')
legacy_sources=re.sub(r'\| (E\d{2}) \|',r'| <a id="\1"></a>\1 |',legacy_sources)
report+='\n## 历史主张与原格来源\n\n'+legacy_sources+'\n\n[成员一完整逐条采用]('+NAME+'/协作深化/11.26整合/逐条采用表.md) · [本轮章节映射与参数衔接]('+NAME+'/协作深化/成员四/采用与章节映射Version5.md)\n'
report=re.sub(r'\[(E\d{2}(?:[、—]E\d{2})*)\](?!\()',lambda m:' · '.join('['+k+'](#'+k+')' for k in re.findall(r'E\d{2}',m[1])) if '—' not in m[1] else '['+m[1]+'](#'+m[1][:3]+')',report)
report=re.sub(r'(!?\[[^\]]*\]\()([^\n)]+)(\))',lambda m:m[1]+link(m[2],'../'+REPORT_NAME)+m[3],report)
write(DEST.parent/REPORT_NAME,report)
review='<h1>本轮采用、核验与模型对照</h1><p>D1-B与旧D2-A已明确，N1-C暂不指定新主模型；未补写个人理由或最终批准。</p><p><a href="indexVersion5.html">返回报告</a></p>'
for name in ['问题处置表Version5.md','采用与章节映射Version5.md','新旧模型差异Version5.md','新模型待选事项Version5.md','独立审阅问题Version5.md','修正与复验Version5.md','交付检查Version5.md']:
 block=render((AUDIT/name).read_text(encoding='utf-8'));block=re.sub(r'href="(?!http|#)([^"]+)"',r'href="协作深化/成员四/\1"',block)
 block=re.sub(r'<table>(.*?)</table>',r'<div class="table-scroll"><table>\1</table></div>',block,flags=re.S)
 review+='<section class="chapter">'+block+'</section>'
write(DEST/'审阅入口Version5.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>整合审阅Version5</title><style>'+style+'main{margin:0 auto}h1{font-size:28px}</style><main>'+html_links(review,'审阅入口Version5.html')+'</main></html>')
write(DEST/'READMEVersion5.md','# 柏楚电子整合Version5\n\n2026-11-30 · 成员四议题分支待团队审核。\n\n[完整图册](indexVersion5.html) · [Markdown](../'+REPORT_NAME+') · [确认与对照](审阅入口Version5.html)\n\nD1-B完成四章整合；旧D2-A仅用于旧20%模型；按N1-C暂不指定新主模型。当前控件为成员三11.12候选局部试算，没有调用旧85.09模型。原件与原包、个人确认原话和原始运行记录本地保留。离线包支持正文、图像、候选数据与交互；原件全文和固定历史链接需联网。候选冻结输入中的原始MD按原字节保留，历史相对链接不是活动文档入口。\n\n统一入口：仓库docs/collaboration/members/lihuiyang/member4_readerVersion5/rebuildVersion5.py。首次完整重建需从官方链接按指纹恢复两份员工权利原件到忽略目录，后续可复用缓存；离线阅读和JS试算不需要下载。旧版未覆盖，原成员三输入不编造Git提交；本轮实际提交另行登记。\n')
manifest=dict(version='Version5',date='2026-11-30',baseline_commit='ca6b60bea09c6b913204850164f692c5d0a2a1db',historical_input_commit='0bf17e2075ce700edf698cfcad60d4274a1a42fa',member2_commit='f570438069e2ad46e58e5629def1cdc6834215f0',member3_source='用户提供的本地交付包',member3_git_commit=None,member3_zip_sha256='cbff70231b327d47c16859e560e06595e9bd308743d5483f8c250434d4c9cf5b',decisions={'D1':'B','old_D2':'A old 20% only','N1':'C no new primary model'},candidate_model_sha256=sha(DEST/'候选模型/模型与底表/模型.json'),candidate_status='shown, not adopted as primary; team approval pending',figures={'original_8-1':'9-1','original_8-2':'10-1'},raw_payloads=0)
write(DEST/'来源与版本Version5.json',json.dumps(manifest,ensure_ascii=False,indent=2))
archive=DEST/(NAME+'_离线阅读包Version5.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p,arc in [(DEST.parent/REPORT_NAME,REPORT_NAME),*[(p,NAME+'/'+p.relative_to(DEST).as_posix()) for p in sorted(DEST.rglob('*')) if p.is_file() and p.suffix!='.zip' and '__pycache__' not in p.parts]]:
  item=zipfile.ZipInfo(arc,date_time=(2026,11,30,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,p.read_bytes())
print(json.dumps(dict(version='Version5',zip_bytes=archive.stat().st_size,zip_sha256=sha(archive),chapters=11,new_primary_model=False),ensure_ascii=False))
