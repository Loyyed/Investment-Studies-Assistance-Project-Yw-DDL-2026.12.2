"""Rebuild member-three handoff from the delivered frozen inputs."""
import subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent
subprocess.run([sys.executable,'-B',str(H/'模型与底表'/'重建.py'),*sys.argv[1:]],check=True)
