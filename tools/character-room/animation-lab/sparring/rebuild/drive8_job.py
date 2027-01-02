"""Supervised export and independent readback."""
from pathlib import Path
import subprocess,sys
for program in ('drive8.py','drive8_check.py'):
    subprocess.run([sys.executable,'-B','-u',str(Path(__file__).with_name(program))],check=True)

