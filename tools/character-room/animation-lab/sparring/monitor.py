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
ROOT = HERE.parents[3]
OUT = ROOT / '.local/sparring-0101'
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
$n.ShowBalloonTip(10000,'Combat motion lab','Worker interrupted. See .local/sparring-0101/progress.log',[System.Windows.Forms.ToolTipIcon]::Warning)
Start-Sleep -Seconds 11
$n.Dispose()"""],timeout=22)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['export','prepare','verify','refine','library','video','audit','allcheck','live','self-test'])
    stage=p.parse_args().stage
    OUT.mkdir(exist_ok=True,parents=True)
    cmd={'export':['node',str(HERE/'export.cjs')], 'prepare':[sys.executable,'-B',str(HERE/'prepare.py')],
         'refine':[sys.executable,'-B',str(HERE/'prepare.py'),'--refine'],
         **{k:[sys.executable,'-B','-u',str(HERE/(k+'.py'))] for k in ('library','video','audit')},
         'live':['node',str(HERE/'live.cjs')], 'allcheck':['node',str(HERE/'allcheck.cjs')], 'verify':['node',str(HERE/'verify.cjs')], 'self-test':[sys.executable,'-c','raise SystemExit(7)']}[stage]
    note(f'{stage} monitor {os.getpid()}')
    try:
        worker=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                creationflags=subprocess.CREATE_NO_WINDOW,text=True,encoding='utf8',errors='replace')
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

