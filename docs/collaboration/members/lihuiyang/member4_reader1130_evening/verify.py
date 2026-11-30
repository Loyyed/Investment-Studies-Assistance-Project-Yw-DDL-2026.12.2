from pathlib import Path
from bs4 import BeautifulSoup as BS
from urllib.parse import unquote,urlsplit
import re,json,sys,zipfile,hashlib,csv
R=Path(__file__).resolve().parents[5];H=Path(__file__).parent;A=R/'报告留存处/柏楚电子证券投资图册11.30日晚新版';M=A.parent/'柏楚电子证券投资分析报告11.30日晚新版.md';md=M.read_text(encoding='utf8');s=BS((A/'index.html').read_text(encoding='utf8'),'html.parser');cons=json.loads((H/'conclusions.json').read_text(encoding='utf8'))
for n,t in enumerate(cons,1):
 sec=s.find(id='ch%02d'%n);assert t in sec.get_text();assert sec.find_all('p')[-1].get_text().startswith(t),(n,sec.find_all('p')[-1].get_text());assert t in md
assert len(s.find(id='ch03').find('table').find_all('th'))==8
assert len(s.find(id='ch03').find('table').find_all('tr'))==6
# 非原稿活动文档递归检查；归档旧链接单独映射，不伪装已恢复
archived=json.loads((A/'晚新版复核/归档路径映射.json').read_text(encoding='utf8'));permitted={(x['来源'],x['原引用']) for x in archived};broken=[];checked=0
for p in [M,*A.rglob('*.md'),*A.rglob('*.html')]:
 t=p.read_text(encoding='utf-8-sig');ishtml=p.suffix=='.html';urls=[x.get(k) for x in BS(t,'html.parser').find_all(['a','img','source']) for k in ['href','src','srcset'] if x.get(k)] if ishtml else re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',t)
 for raw in urls:
  u=urlsplit(unquote(raw.strip('<>')))
  if u.scheme or u.netloc:continue
  target=(p.parent/u.path).resolve() if u.path else p
  if not target.is_file():
   rel=p.relative_to(A).as_posix() if p!=M else p.name
   if (rel,raw) not in permitted:broken.append([rel,raw])
   continue
  checked+=1
  # Markdown自动标题锚点由GitHub生成，HTML显式锚点检查
  if u.fragment and target.suffix=='.html':
   if not BS(target.read_text(encoding='utf8'),'html.parser').find(id=u.fragment):broken.append([str(p),raw,'fragment'])
assert not broken,broken
# 原稿、冻结公式及输入字节保护
S=A.parent/'柏楚电子证券投资图册11.30新版';preserved=0
for p in S.rglob('*'):
 if p.is_file() and ('冻结输入' in p.parts or '成员一原稿' in p.parts or '成员二正式原稿' in p.parts or '公式' in p.parts):
  assert p.read_bytes()==(A/p.relative_to(S)).read_bytes(),p;preserved+=1
with zipfile.ZipFile(next(A.glob('*.zip'))) as z:
 assert z.testzip() is None
 for n in z.namelist():assert z.read(n)==(A.parent/n).read_bytes(),n
 dest=R/'.local/evening/unpacked';dest.mkdir(parents=True,exist_ok=True);z.extractall(dest)
result={'status':'passed','chapters':11,'localConclusions':13,'activeDocumentLinks':checked,'archivedLegacyLinksMapped':len(archived),'equivalent':sum(x['状态']=='等效入口' for x in archived),'remoteRecovery':sum(x['状态']=='原仓库恢复入口（联网）' for x in archived),'missingExplicit':sum(x['状态'].startswith('原布局依赖') for x in archived),'preservedFiles':preserved,'zipEntries':len(z.namelist()),'zipSHA256':hashlib.sha256(next(A.glob('*.zip')).read_bytes()).hexdigest()}
(R/'.local/evening/static.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(result,ensure_ascii=False))
