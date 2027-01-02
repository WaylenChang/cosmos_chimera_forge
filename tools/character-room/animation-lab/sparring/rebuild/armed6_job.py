"""Owned R6 worker. Run the small independent readback tasks under a single supervisor."""
from pathlib import Path
import subprocess,sys
D=Path(__file__).resolve().parent
def command(name,*args):
    return (['node'] if name.endswith('.cjs') else [sys.executable,'-B','-u'])+[str(D/name),*args]
subprocess.run(command('armed6.py'),check=True)
jobs=[subprocess.Popen(command(name,*args)) for name,args in [('armed6_check.py',['--dense']),('armed6_limbs.py',['--dense']),('armed6_test.cjs',[])]]
out=[job.wait() for job in jobs]
if any(out):raise RuntimeError(str(out))
subprocess.run(command('armed6_sheet.cjs'),check=True)
subprocess.run(command('armed6_pack.py'),check=True)

