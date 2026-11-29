"""Export the unified build through a public allow-list; retain private full editions locally."""
from pathlib import Path
from urllib.parse import unquote,urlsplit,quote
import json,re,shutil,hashlib,zipfile,csv,os
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
NAME='柏楚电子证券投资图册11.26新版Version4';BASE_NAME='柏楚电子证券投资图册11.26新版'
SRC=ROOT/'.local/member4-v4-build/报告留存处'/NAME
DEST=ROOT/'报告留存处'/NAME;DEST.mkdir(parents=True,exist_ok=True)
BASE=ROOT/'报告留存处'/BASE_NAME
BASE_SHA='0bf17e2075ce700edf698cfcad60d4274a1a42fa'
REPO='https://github.com/Loyyed/Investment-Studies-Assistance-Project-Yw-DDL-2026.12.2'
REPORT_NAME='柏楚电子证券投资分析报告11.26新版Version4.md'
def write(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf-8',newline='\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
selected=[]
for directory in ['第三轮/charts','第四轮/charts']:
 selected += [p.relative_to(SRC).as_posix() for p in (SRC/directory).glob('*') if p.suffix in ['.svg','.png']]
selected += ['第一轮/清洗底表.csv','第三轮/图表取数.csv','第三轮/图表映射.json','第三轮/主张来源映射.csv','第三轮/原格索引.csv','第三轮/合同负债补充原格.csv','协作深化/成员一/护城河因果图.svg','协作深化/11.26整合/逐条采用表.md','协作深化/11.26整合/八篇文章采用表.md','第四轮/输入指纹.json','第四轮/交互比对样本.json']
models=json.loads((SRC/'协作深化/成员四/模型一致性Version4.json').read_text(encoding='utf-8'))
selected += ['第四轮/'+r['file'] for r in models]
for rel in sorted(set(selected)):
 p=SRC/rel;target=DEST/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
for name in ['问题处置表Version4.md','对应成员核对单Version4.md','修改前后对照Version4.md','定向补证与条件复算Version4.json','条件比较复验Version4.json','逐图核对Version4.json','模型一致性Version4.json']:
 p=SRC/'协作深化/成员四'/name;target=DEST/'协作深化/成员四'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
shutil.copy2(HERE/'交付检查Version4.md',DEST/'协作深化/成员四/交付检查Version4.md')

external=[]
def github_file(rel,fragment='',raw=False):
 return (('https://raw.githubusercontent.com/Loyyed/Investment-Studies-Assistance-Project-Yw-DDL-2026.12.2/'+BASE_SHA+'/') if raw else REPO+'/blob/'+BASE_SHA+'/')+quote(rel,safe='/')+fragment
def link(url,relative,kind='href'):
 u=urlsplit(unquote(url))
 if u.scheme or not u.path:return url
 # Keep genuine exported files local, including the report beside the atlas.
 target=(DEST/relative).parent/u.path
 if target.resolve().is_relative_to(DEST.resolve()) and (target.is_file() or target.name in ['READMEVersion4.md','indexVersion4.html','审阅入口Version4.html','index.html','来源与版本Version4.json']):return url
 if target.resolve()==(DEST.parent/REPORT_NAME).resolve():return url
 if any(w in u.path for w in ['会话','签署','步骤完成','验收记录','方法与写作检查','依据与路线']):
  return os.path.relpath(DEST/'协作深化/成员四/问题处置表Version4.md',(DEST/relative).parent).replace('\\','/')+'#human'
 full=(SRC/relative).parent/u.path
 try:rel=full.resolve().relative_to(SRC.resolve()).as_posix()
 except ValueError:
  rel=u.path.replace(NAME,BASE_NAME).lstrip('../')
  if not rel.startswith('报告留存处/'):rel='报告留存处/'+rel
 else:rel='报告留存处/'+BASE_NAME+'/'+rel
 fragment=('#'+u.fragment) if u.fragment else ''
 # Annual reports point to the issuer disclosure host, retaining physical PDF pages.
 match=re.match(r'(\d{4}-\d{2}-\d{2})_.*_(\d+)\.pdf$',Path(u.path).name,re.I)
 if match:result='https://static.cninfo.com.cn/finalpage/'+match[1]+'/'+match[2]+'.PDF'+fragment
 else:result=github_file(rel,fragment,raw=Path(u.path).suffix.lower()=='.pdf')
 external.append(dict(source=relative,original=url,url=result,requires_network=True))
 return result
def html_links(text,relative):
 def repl(m):
  key,url=m[1],m[2]
  if key=='srcset':
   # Existing picture sources contain a single source, without density descriptors.
   assert ',' not in url and ' ' not in url,url
  mapped=link(url,relative,key)
  mark=' data-requires-network="true"' if key=='href' and mapped.startswith('http') else ''
  return key+'="'+mapped+'"'+mark
 return re.sub(r'(href|src|srcset)="([^"]+)"',repl,text)
def markdown_links(text,relative):
 return re.sub(r'(!?\[[^\]]*\]\()([^\n)]+)(\))',lambda m:m[1]+link(m[2],relative)+m[3],text)

page=(SRC/'indexVersion4.html').read_text(encoding='utf-8')
page=page.replace('本地待审','议题分支待审')
notice='<p class="review-scope">离线包包含正文、图件、底表与交互；原件全文及既有历史资料通过标明的来源链接联网查阅。本稿供团队审核，D1/D2及成员三新交付仍待处理。</p>'
page=page.replace('</header>',notice+'</header>',1)
write(DEST/'indexVersion4.html',re.sub(r'[ \t]+\n','\n',html_links(page,'indexVersion4.html')))
write(DEST/'index.html','<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=indexVersion4.html"><a href="indexVersion4.html">打开Version4待审稿</a></html>')
review=(SRC/'审阅入口Version4.html').read_text(encoding='utf-8').replace('本地待审','议题分支待审')
write(DEST/'审阅入口Version4.html',html_links(review,'审阅入口Version4.html'))
md=(SRC.parent/REPORT_NAME).read_text(encoding='utf-8').replace('本地待审','议题分支待审')
# The report is one directory above the atlas; adapt its links through the same resolver.
md=markdown_links(md,'../'+REPORT_NAME)
write(DEST.parent/REPORT_NAME,md)
for p in DEST.rglob('*.md'):
 write(p,markdown_links(p.read_text(encoding='utf-8'),p.relative_to(DEST).as_posix()))
write(DEST/'READMEVersion4.md',f'''# 柏楚电子成员四阅读整合 Version4

2026-11-29 · 议题分支待团队审核。研究输入main `{BASE_SHA}`，不代表正式报告发布或main合并。

[完整图册](indexVersion4.html) · [审阅与选择](审阅入口Version4.html) · [Markdown](../{REPORT_NAME}) · [问题处置](协作深化/成员四/问题处置表Version4.md) · [实际交付检查](协作深化/成员四/交付检查Version4.md)

完整解压`{NAME}_离线阅读包Version4.zip`，打开indexVersion4.html。正文、图像、底表、年份与估值交互离线可用；原件全文和未复制的历史材料使用官方及固定提交链接，**需要联网**。分享版不新增PDF原件、私人会话、签署明细或机器运行事件，本地旧完整版保留。

首页有护城河、利润现金、预测估值三条路线。19个模型/数值文件与main冻结输入一致；435条图表记录一致。模型仍为2025年末条件测算，尚未接上已指定的2026-11-12信息与股东权利窗口。D1/D2没有被一般授权替代，成员二未整章采用，成员三新交付未定位。

在仓库根目录运行`python -X utf8 docs/collaboration/members/lihuiyang/member4_readerVersion4/rebuildVersion4.py`。它在忽略目录调用原11.26统一生成链，再按白名单输出本分享版。依赖、验收和团队关口见同目录READMEVersion4.md。旧版本未覆盖。
''')
for row in models:assert sha(DEST/'第四轮'/row['file'])==row['sha256'],row['file']
def csvrows(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
assert csvrows(DEST/'第三轮/图表取数.csv')==csvrows(BASE/'第三轮/图表取数.csv')
manifest=dict(date='2026-11-29',status='branch review candidate; not final approval',base_commit=BASE_SHA,member1_source='63fc83d9dff03e849ec7585b8e838f6cad4acf4b',member2_candidate='f570438069e2ad46e58e5629def1cdc6834215f0',member3_new_delivery='not located; not adopted',pending_decisions=['D1','D2'],model_files=models,chart_data_rows=435,raw_payloads_in_export=0,external_source_links=external)
write(DEST/'来源与版本Version4.json',json.dumps(manifest,ensure_ascii=False,indent=2))
archive=DEST/(NAME+'_离线阅读包Version4.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for p,arc in [(DEST.parent/REPORT_NAME,REPORT_NAME),*[(p,NAME+'/'+p.relative_to(DEST).as_posix()) for p in sorted(DEST.rglob('*')) if p.is_file() and p.suffix!='.zip']]:
  item=zipfile.ZipInfo(arc,date_time=(2026,11,29,0,0,0));item.compress_type=zipfile.ZIP_DEFLATED;z.writestr(item,p.read_bytes())
assert not any(p.suffix.lower() in ['.pdf','.pem','.key','.docx'] for p in DEST.rglob('*'))
print(json.dumps(dict(export=NAME,model_files_unchanged=len(models),raw_payloads=0,zip_bytes=archive.stat().st_size,zip_sha256=sha(archive)),ensure_ascii=False))
