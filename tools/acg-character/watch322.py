"""Supervise the remaining three focused clips and publish progress."""
import ctypes,os,subprocess,sys,time,traceback,html
from report322 import room,report
trial,=sys.argv[1:]
if not trial.isidentifier():raise ValueError(trial)
out=room.parent/('focus322_'+trial)
target=room.parent/'focus322_checks'
def status(msg,done=False):
    p=out/'status.tmp'
    p.write_text('<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=8>')+'<h1>雨森 322</h1><pre>'+html.escape(msg)+'</pre><a href="index.html">321 / 322</a>',encoding='utf8')
    p.replace(out/'status.html')
def run():
    if target.exists():raise FileExistsError(target)
    if not ctypes.windll.user32.MessageBoxW:raise RuntimeError('Missing desktop alert')
    (out/'alert-test.txt').write_text('Failure destination writable. Windows desktop alert resolved.')
    start=time.monotonic()
    with (out/'worker.log').open('w') as log:
        worker=subprocess.Popen([sys.executable,'-B','-u','survey322.py','checks','getup','defeated','dodge_miss'],stdout=log,stderr=subprocess.STDOUT)
        while worker.poll() is None:
            progress=target/'progress.log'
            if not progress.exists():progress=target/'mount.json'
            age=time.time()-progress.stat().st_mtime if progress.exists() else time.monotonic()-start
            if age>600:raise TimeoutError('Stalled. Inspect surviving processes before any restart.')
            status(f'chr_pet_s 1/4 OK | watchdog {os.getpid()} | worker {worker.pid} | {time.monotonic()-start:.0f}s\n'+(progress.read_text() if progress.exists() else 'Starting'))
            time.sleep(5)
        if worker.returncode:raise RuntimeError('Replay stopped. See worker.log')
    from resume_cut322 import audit
    audit([trial,'checks'])
    report([trial,'checks'])
    status('4/4 完成，尚未採用',True)
if __name__=='__main__':
    try:run()
    except BaseException:
        message=traceback.format_exc()
        (out/'failed.txt').write_text(message,encoding='utf8')
        status(message,True)
        ctypes.windll.user32.MessageBoxW(None,message[-450:],'Amemori 322 interrupted',0x10010)
        raise
