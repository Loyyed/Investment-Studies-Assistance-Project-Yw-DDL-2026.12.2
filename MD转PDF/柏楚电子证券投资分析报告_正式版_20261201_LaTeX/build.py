from pathlib import Path
import os,sys,shutil,subprocess,tempfile
H=Path(__file__).parent;target=H.parent/(H.name.removesuffix('_LaTeX')+'.pdf')
texbin=os.environ.get('TEXLIVE_BIN','D:/texlive/2023/bin/windows')
env=os.environ.copy();env['PATH']=texbin+os.pathsep+env.get('PATH','');env['PYTHONUTF8']='1'
cache=Path(os.environ.get('FORMAL_BUILD_DIR',str(Path(tempfile.gettempdir())/'bochu-formal-build')));cache.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,'-X','utf8',str(H/'prepare.py')],cwd=H,env=env,check=True)
subprocess.run([str(Path(texbin)/'latexmk.exe'),'-xelatex','-outdir='+str(cache),'-interaction=nonstopmode','-halt-on-error','main.tex'],cwd=H,env=env,check=True)
shutil.copy2(cache/'main.pdf',target);print(target)
