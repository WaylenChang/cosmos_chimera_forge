"""Owned R7 worker. Run the small independent readback tasks under a single supervisor."""
from pathlib import Path
import subprocess,sys
D=Path(__file__).resolve().parent
def command(name,*args):
    return (['node'] if name.endswith('.cjs') else [sys.executable,'-B','-u'])+[str(D/name),*args]
subprocess.run(command('flow7.py'),check=True)
jobs=[subprocess.Popen(command(name,*args)) for name,args in [('flow7_check.py',[]),('flow7_check.py',['--limbs']),('flow7_test.cjs',[])]]
out=[job.wait() for job in jobs]
if any(out):raise RuntimeError(str(out))
subprocess.run(command('flow7_pack.py'),check=True)


