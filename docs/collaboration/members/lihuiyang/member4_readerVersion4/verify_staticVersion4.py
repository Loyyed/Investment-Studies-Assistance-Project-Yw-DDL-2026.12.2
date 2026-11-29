"""Verify the actual public candidate, including ZIP contents and privacy boundaries."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
from html.parser import HTMLParser
import json,re,csv,hashlib,zipfile,sys
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.local/reader-deps'))
import mistune
NAME='柏楚电子证券投资图册11.26新版Version4';ATLAS=ROOT/'报告留存处'/NAME
report=ATLAS.parent/'柏楚电子证券投资分析报告11.26新版Version4.md'
class Text(HTMLParser):
 def __init__(self):super().__init__();self.text=[];self.links=[]
 def handle_data(self,s):self.text.append(s)
 def handle_starttag(self,t,attrs):
  for k,v in attrs:
   if k in ['href','src','srcset']:self.links.append(v)
def plain(s):
 p=Text();p.feed(s);return ''.join(p.text)
def norm(s):
 s=re.sub(r'\[?E\d{2}(?:[、–—-]E?\d{2})*\]?','',s);s=re.sub(r'M1-\d{2}','',s)
 return re.sub(r'[^\w\u3400-\u9fff]','',s)
md=report.read_text(encoding='utf-8');page=(ATLAS/'indexVersion4.html').read_text(encoding='utf-8')
render=mistune.create_markdown(escape=False,plugins=['table']);parts=re.split(r'<a id="ch(\d{2})"></a>',md)[1:];count=0
for i in range(0,len(parts),2):
 key,body=parts[i:i+2];body=body.split('## 依据与来源',1)[0] if key=='11' else body
 found=re.search(r'<section[^>]*id="ch'+key+r'"[^>]*>(.*?)</section>',page,re.S);assert found,key
 visible=norm(plain(found[1]))
 for para in re.findall(r'<p>(.*?)</p>',render(body),re.S):
  text=plain(para).strip()
  if len(text)<45 or '<img' in para or text.startswith(('对象：','本图回答：','图 ')):continue
  assert norm(text) in visible,(key,text[:80]);count+=1
local=external=0
for p in [report,*ATLAS.rglob('*.md'),*ATLAS.rglob('*.html')]:
 text=p.read_text(encoding='utf-8')
 if p.suffix=='.html':parser=Text();parser.feed(text);links=parser.links
 else:links=re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',text)
 for link in links:
  u=urlsplit(unquote(link))
  if u.scheme:external+=1;continue
  if not u.path:continue
  local+=1;assert (p.parent/u.path).is_file(),(p.name,link)
models=json.loads((ATLAS/'协作深化/成员四/模型一致性Version4.json').read_text(encoding='utf-8'))
for item in models:assert hashlib.sha256((ATLAS/'第四轮'/item['file']).read_bytes()).hexdigest()==item['sha256']
def csvrows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
chart_rows=csvrows(ATLAS/'第三轮/图表取数.csv')
assert chart_rows==csvrows(ROOT/'报告留存处/柏楚电子证券投资图册11.26新版/第三轮/图表取数.csv') and len(chart_rows)==435
for p in [report,*ATLAS.rglob('*'),*HERE.rglob('*')]:
 if not p.is_file():continue
 assert p.suffix.lower() not in ['.pdf','.pem','.key','.docx','.xlsx'],p.name
 assert not any(w in p.name for w in ['会话','运行状态','输入与执行状态','审核时离线包']),p.name
 if p.suffix not in ['.md','.html','.json','.csv','.py','.cjs','.svg','.txt']:continue
 text=p.read_text(encoding='utf-8-sig')
 bad=re.search(r'[CD]:[\\/]Users[\\/]|D:[\\/]投资学|'+('wx'+'id_')+r'|github_pat_[A-Za-z0-9]+|ghp_[A-Za-z0-9]{20,}',text)
 assert not bad,(p.name,'private path or credential pattern')
archive=ATLAS/(NAME+'_离线阅读包Version4.zip')
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert all(not n.lower().endswith(('.pdf','.pem','.key','.docx','.xlsx')) for n in z.namelist())
 for entry in z.namelist():
  p=ATLAS.parent/entry
  assert p.read_bytes()==z.read(entry),entry
result=dict(status='passed',date='2026-11-29',chapters=len(parts)//2,matched_paragraphs=count,local_file_links=local,external_links=external,models_unchanged=len(models),chart_data_rows=435,zip_entries=len(z.namelist()),raw_payloads=0,private_records_exported=0,final_human_approval=False)
out=ROOT/'.local/member4-v4-qa';out.mkdir(parents=True,exist_ok=True)
(out/'静态检查Version4.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
