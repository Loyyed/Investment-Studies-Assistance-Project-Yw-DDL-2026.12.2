from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlsplit
from decimal import Decimal as D
import re,json,sys,zipfile,csv,hashlib
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'.local/reader-deps'));import mistune
NAME='柏楚电子证券投资图册11.26新版Version5';A=ROOT/'报告留存处'/NAME;report=A.parent/'柏楚电子证券投资分析报告11.26新版Version5.md'
class T(HTMLParser):
 def __init__(self):super().__init__();self.text=[];self.links=[]
 def handle_data(self,s):self.text.append(s)
 def handle_starttag(self,t,attrs):
  for k,v in attrs:
   if k in ['href','src','srcset']:self.links.append(v)
def plain(s):
 p=T();p.feed(s);return ''.join(p.text)
def norm(s):return re.sub(r'[^\w\u3400-\u9fff]','',s)
md=report.read_text(encoding='utf-8');page=(A/'indexVersion5.html').read_text(encoding='utf-8');render=mistune.create_markdown(escape=False,plugins=['table'])
parts=re.split(r'<a id="ch(\d{2})"></a>',md)[1:];matched=0
for i in range(0,len(parts),2):
 key,body=parts[i:i+2]
 if key=='11':body=body.split('## 新候选主要来源',1)[0]
 section=re.search(r'<section[^>]*id="ch'+key+r'"[^>]*>(.*?)</section>',page,re.S);assert section,key
 text=norm(plain(section[1]))
 for p in re.findall(r'<p>(.*?)</p>',render(body),re.S):
  s=plain(p).strip()
  if len(s)<40 or '<img' in p or s.startswith(('对象：','图 ')):continue
  assert norm(s) in text,(key,s[:110]);matched+=1
m2=0
for num in [3,4,5,6]:
 src=(HERE/f'成员二采用源/第{num:02}章_替换稿.md').read_text(encoding='utf-8')
 body=parts[parts.index(f'{num:02}')+1]
 body=body.replace('经营活动产生的现金流量净额（CFO）','CFO')
 for p in src.split('\n\n'):
  if p.startswith('#') or '{{' in p or len(p.strip())<20:continue
  assert norm(plain(render(p))) in norm(plain(render(body))),(num,p[:80]);m2+=1
count=0;external=0
docs=[report,A/'indexVersion5.html',A/'审阅入口Version5.html',A/'READMEVersion5.md',*list((A/'协作深化/成员四').glob('*.md'))]
for p in docs:
 s=p.read_text(encoding='utf-8')
 if p.suffix=='.html':q=T();q.feed(s);urls=q.links
 else:urls=re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',s)
 for url in urls:
  u=urlsplit(unquote(url))
  if u.scheme:external+=1;continue
  target=(p.parent/u.path) if u.path else p
  assert target.is_file(),(p.name,url)
  if u.fragment:
   target_text=target.read_text(encoding='utf-8')
   assert re.search(r'id=[\"\x27]'+re.escape(u.fragment)+r'[\"\x27]',target_text),(p.name,url,'anchor')
  if u.path:count+=1
M=json.loads((A/'候选模型/模型与底表/模型.json').read_text(encoding='utf-8'));original=json.loads((HERE/'候选模型源/模型与底表/模型.json').read_text(encoding='utf-8'))
for key,s in M['scenarios'].items():
 assert abs(D(s['equity_bridge']['per_share'])-D(original['scenarios'][key]['equity_bridge']['per_share']))<D('1e-9')
assert 'id="calcResult"' not in page and 'id="case5"' in page and 'N1-C' in page
for p in [report,*A.rglob('*'),*HERE.rglob('*')]:
 if not p.is_file():continue
 assert p.suffix.lower() not in ['.pdf','.pem','.key','.docx','.xlsx'],p.name
 if p.suffix in ['.md','.html','.json','.csv','.py','.js','.cjs','.svg','.txt']:
  text=p.read_text(encoding='utf-8-sig');assert not re.search(r'[CD]:[\\/]Users[\\/]|/Users/[a-z]|github_pat_[A-Za-z0-9]+|ghp_[A-Za-z0-9]{20,}',text),p.name
with zipfile.ZipFile(A/(NAME+'_离线阅读包Version5.zip')) as z:
 assert z.testzip() is None
 for n in z.namelist():assert (A.parent/n).read_bytes()==z.read(n),n
out=ROOT/'.local/member4-v5-qa';out.mkdir(exist_ok=True)
result=dict(status='passed',version='Version5',date='2026-11-30',chapters=len(parts)//2,md_html_paragraphs=matched,m2_full_paragraphs=m2,active_local_links=count,external_links=external,model_scope='member-three candidate only; N1-C no primary model',zip_entries=len(z.namelist()),new_primary_model_approved=False)
(out/'静态检查Version5.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
