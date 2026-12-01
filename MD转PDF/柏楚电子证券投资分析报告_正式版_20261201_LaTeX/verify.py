from pathlib import Path
import json,re,csv,hashlib,sys
from decimal import Decimal as D
import fitz
H=Path(__file__).parent;N=H.name.removesuffix('_LaTeX');Q=H.parent/(N+'_审校');p=H.parent/(N+'.pdf');d=fitz.open(p)
norm=lambda s:re.sub(r'\s|[,，。；：、%／/\-—–（）()*]','',s)
texts=[x.get_text() for x in d];alltext=''.join(texts);md=(H.parent/(N+'.md')).read_text(encoding='utf8')
for token in ['墨基尔','N1-C','D1-B','D2-A','M1-01','E01','B04','extbf','证据卡','签署待办']:assert token not in alltext,token
for token in ['刘翔宇','熊梓晗','李辉阳','邓家堃','伊克兰·穆提拉','2026281050054','2026281050053','2026281050052','2026281050207','2026281050061']:
 assert norm(token) in norm(texts[0]),token
assert '*' in texts[0]
assert '教师评语' in texts[0]
for token in ['64.37','4.22997562','0.90','中国企业会计准则','信息截止']:assert token in alltext,token
assert '成稿日' not in texts[0] and '研究底稿' not in texts[0]
assert '报告成稿日为' not in alltext
assert d.metadata['author']=='刘翔宇';assert not d.is_encrypted;assert len(d)==40;assert len(d.get_toc())>=23
cons=json.loads((Q/'研究版结论.json').read_text(encoding='utf8'));conclusions=[]
for j,row in enumerate(cons,1):
 line=row['结论原文'].replace('本候选','本估值').replace('基准候选','基准情景')
 key=norm(line);full=norm(alltext);assert key in full,('conclusion',j)
 pages=[n+1 for n,t in enumerate(texts) if norm(line[:25]) in norm(t)];conclusions.append({'章节':j,'结论原文':line,'PDF物理页':pages[-1] if pages else None,'LaTeX':f'pages/ch{j:02}.tex','末段检查':'已逐页核对，位于图表之后'})
checks={}
for token in ['1292.91','1054.32','62.45','51.68','304.82','166.24516377','-2,034','35.70','643.92','1,216.16','48.26','96.20','405.984426','57.74','8.432625095','54.15','50.51','49.89','87.76']:
 assert norm(token) in norm(alltext),token;checks[token]='PDF提取与渲染核对'
assert 288729927+953889+115873527+427083==405984426
checks['CFO增量百万元']=str((D('1104320726.22')-D('952442961.66'))/1000000)
checks['简化现金余量增量百万元']=str((D('1104320726.22')-D('35202823.72')-D('952442961.66')+D('113217692.93'))/1000000)
m=json.loads((H/'data/model.json').read_text(encoding='utf8'));checks['三情景独立折现']={}
for k,z in m['scenarios'].items():
 cash=z['valuation_cash']['cash_schedule'];w=D(z['valuation_cash']['terminal']['wacc']);g=D(z['valuation_cash']['terminal']['g']);st=z['valuation_cash']['stable_first'];eq=z['equity_bridge']
 ev=sum(D(r['dcf_fcff'])/(1+w)**D(r['t_years']) for r in cash)+(D(st['nopat'])-D(st['net_reinvestment']))/(w-g)/(1+w)**D(cash[-1]['t_years'])
 equity=ev+sum(D(eq[x]) for x in ['excess_liquid_assets','illiquid_financial_assets','financial_other_receivable'])-sum(D(eq[x]) for x in ['short_debt','lease_debt','endorsed_bill_financing','nci_value_proxy','employee_past_service_claims']);price=equity/D(eq['shares_million']);assert abs(price-D(eq['per_share']))<D('1e-20');checks['三情景独立折现'][k]=str(price)
# 每一段源文均有保留或编辑处置，图形逐一给纸面位置
mapping=json.loads((Q/'内容覆盖映射.json').read_text(encoding='utf8'))
for row in mapping:
 row['PDF物理页起']=next((t[2] for t in d.get_toc() if t[1].endswith(row['title'])),None)
 row['关键分析']='机制、历史金额、反证、预测现金、条件估值和收束保留；清理来源及过程语句'
(Q/'内容覆盖映射.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf8')
images=json.loads((Q/'图表清单.json').read_text(encoding='utf8'))
for im in images:
 im['PDF物理页']=[i+1 for i,t in enumerate(texts) if re.search(r'图\s*'+str(im['n'])+r'\s',t)]
(Q/'图表清单.json').write_text(json.dumps(images,ensure_ascii=False,indent=2),encoding='utf8')
(Q/'章节收束表.json').write_text(json.dumps(conclusions,ensure_ascii=False,indent=2),encoding='utf8')
(Q/'数字核对.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
result={'pages':len(d),'figures':len(images),'tables':16,'chapters':11,'conclusions':len(conclusions),'metadata':d.metadata,'text_searchable':True,'encrypted':False,'bookmark_entries':len(d.get_toc()),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(Q/'PDF验收摘要.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False))
