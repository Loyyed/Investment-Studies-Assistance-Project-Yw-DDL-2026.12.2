"""Portable entry: all numerical inputs and formulas are delivered locally."""
import argparse,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--figures',action='store_true',help='另重建Matplotlib正式图件');args=p.parse_args()
if not args.check:subprocess.run([sys.executable,'-B',str(H/'build.py')],check=True)
subprocess.run([sys.executable,'-B',str(H/'verify.py')],check=True)
if args.figures:subprocess.run([sys.executable,'-B',str(H/'figures.py')],check=True)
