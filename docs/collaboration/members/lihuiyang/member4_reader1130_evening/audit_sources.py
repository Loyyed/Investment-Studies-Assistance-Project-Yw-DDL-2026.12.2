import sys,json,hashlib,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[5]/'.local/evening-deps'))
import fitz
BASE=Path('D:/投资学'); ROOT=Path(__file__).resolve().parents[5];O=Path(__file__).parent
sys.path.insert(0,str(BASE/'投资学工作空间/scripts'))
from review_store import ReviewStore as W
s=W(BASE/'投资学工作空间');f=s.facts();ch=s.change_facts()
sys.path.insert(0,str(ROOT/'shared/预选公司原生运行时'))
try:
 from companybench.core import ReviewStore as C
except ImportError:
 sys.path.insert(0,str(ROOT/'shared/runtime'));from companybench.core import ReviewStore as C
project=BASE/'688188-deep-research-batch-2/companies/688188_柏楚电子'
f2=C(project).facts()
manifest=json.loads((project/'sources/manifest.json').read_text(encoding='utf8'))
(ROOT/'.local/evening/facts-current.json').write_text(json.dumps({'actor':'Codex实施Agent','human_confirmation':False,'workspace_facts':f,'change_facts':ch,'company_facts':f2},ensure_ascii=False,indent=2),encoding='utf8')
print('FACT_COUNTS',len(f),len(ch),len(f2));print(str(manifest)[:2000])

rows=[]
for y,pages in [(2023,[105,106,184]),(2024,[153,185]),(2025,[202,228,236])]:
 item=next(x for x in manifest['sources'] if ('年度报告' in x.get('original_name','') and '摘要' not in x.get('original_name','') and x.get('sha256')=={2023:'93fdca19fb7b31a44ef6ba2351e98bec41188f89831c1107ee6964a9f50dff85',2024:'45',2025:'e12688b3c2e80e63fae0008983426c644a0ca5bc0da6bed30f9b45f635ecfed2'}.get(y)) ) if y!=2024 else next(x for x in manifest['sources'] if '1222993275' in x['path'])
 path=project/item['path'];actual=hashlib.sha256(path.read_bytes()).hexdigest();assert actual==item['sha256'];doc=fitz.open(path)
 for page in pages:
  t=doc[page-1].get_text();rows.append({'year':y,'physical_page':page,'sha256':actual,'text':t})
(ROOT/'.local/evening/原页核对.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
for r in rows:
 print(r['year'],r['physical_page'],r['text'][:120] if r['physical_page'] in [105,106,184,153] else r['text'])
