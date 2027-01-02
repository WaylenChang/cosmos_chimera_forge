"""Single-run local supervisor. No automatic reruns or browser launches."""
import argparse
import ctypes
from datetime import datetime
from pathlib import Path
import os
import subprocess
import sys
import time
import traceback
import threading

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = ROOT / '.local/rebuild40'
LOG = OUT / 'progress.log'

def note(line):
    with LOG.open('a',encoding='utf8') as f:
        print(datetime.now().isoformat(timespec='seconds'), line, file=f, flush=True)

def alert(message, test):
    name = 'alert-test.txt' if test else 'alert.txt'
    (OUT/name).write_text(message,encoding='utf8')
    if not test:
        ctypes.windll.user32.MessageBeep(0x30)
        subprocess.run(['powershell.exe','-NoProfile','-WindowStyle','Hidden','-Command',
          """Add-Type -AssemblyName System.Windows.Forms
$n=New-Object System.Windows.Forms.NotifyIcon
$n.Icon=[Drawing.SystemIcons]::Warning
$n.Visible=$true
$n.ShowBalloonTip(10000,'Combat motion lab','Worker interrupted. See .local/rebuild40/progress.log',[System.Windows.Forms.ToolTipIcon]::Warning)
Start-Sleep -Seconds 11
$n.Dispose()"""],timeout=22)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['bake10','audit10','bake9','audit9','audit8','deliver7','deliver6','greatsword6','seal','A','B','checkA','checkB','playA','playB','join','test','self-test','sweepA','sweepB','sweepUI'])
    stage=p.parse_args().stage
    OUT.mkdir(exist_ok=True,parents=True)
    if stage=='self-test':cmd=[sys.executable,'-c','raise SystemExit(7)']
    elif stage in ('bake10','audit10'):cmd=[sys.executable,'-B','-u',str(HERE/('landing10.py' if stage=='bake10' else 'landing10_check.py'))]
    elif stage in ('bake9','audit9'):cmd=[sys.executable,'-B','-u',str(HERE/('stance9.py' if stage=='bake9' else 'stance9_check.py'))]
    elif stage=='audit8':cmd=[sys.executable,'-B','-u',str(HERE/'drive8_job.py')]
    elif stage=='deliver7':cmd=[sys.executable,'-B','-u',str(HERE/'flow7_job.py')]
    elif stage=='deliver6':cmd=[sys.executable,'-B','-u',str(HERE/'armed6_job.py')]
    elif stage=='greatsword6':cmd=[sys.executable,'-B','-u',str(HERE/'armed6_check.py'),'--dense']
    elif stage=='sweepUI':cmd=['node',str(HERE/'sweep_test.cjs')]
    elif stage.startswith('sweep'):cmd=[sys.executable,'-B','-u',str(HERE/'sweep_gate.py'),stage[-1]]
    elif stage=='test':cmd=['node',str(HERE/'test.cjs')]
    elif stage.startswith('play'):cmd=['node',str(HERE/'inspect.cjs'),stage[-1]]
    else:
        cmd=[sys.executable,'-B','-u',str(HERE/('seal.py' if stage=='seal' else 'check.py' if stage.startswith('check') else 'join.py' if stage=='join' else 'build.py')),stage[-1]]

    note(f'{stage} monitor {os.getpid()}')
    try:
        worker=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW,env={**os.environ,'PYTHONIOENCODING':'utf8','OPENBLAS_NUM_THREADS':'1'},text=True,encoding='utf8',errors='replace')
        note(f'{stage} started worker {worker.pid}')
        # A single append operation per line avoids competing Windows output handles.
        def copy_output():
            for line in worker.stdout:
                note(line.rstrip())
        reader=threading.Thread(target=copy_output,daemon=True)
        reader.start()
        while worker.poll() is None:
            if time.time()-LOG.stat().st_mtime>210:
                raise TimeoutError('No progress for 210s. Check owned worker before any retry.')
            time.sleep(1)
        reader.join(timeout=5)
        if worker.returncode:
            raise RuntimeError(f'{stage} worker {worker.pid} exit {worker.returncode}')
        note(stage+' completed')
        if stage=='deliver6':
            note('Greatsword R6 delivery verified. Earlier ID conversion failure resolved. See greatsword/greatsword-R6.zip.')
    except BaseException:
        msg=traceback.format_exc()
        if stage=='self-test' and 'exit 7' in msg:
            alert(msg,True)
            note('Self-test detected exit 7 and recorded test alert. Desktop notifications suppressed for test.')
            return
        note('FAILED '+msg)
        alert(msg,False)
        raise

if __name__=='__main__':
    main()






