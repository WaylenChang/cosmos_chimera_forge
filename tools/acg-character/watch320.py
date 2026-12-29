"""Supervise the remaining three focused clips and publish progress."""
import ctypes,os,subprocess,sys,time,traceback,html
from report320 import room,report
out=room.parent/'focus320_pair'
target=room.parent/'focus320_checks'
def status(msg,done=False):
    p=out/'status.tmp'
    p.write_text('<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=8>')+'<h1>雨森 320</h1><pre>'+html.escape(msg)+'</pre><a href="index.html">318 / 319 / 320</a>',encoding='utf8')
    p.replace(out/'status.html')
def run():
    if target.exists():raise FileExistsError(target)
    alert=ctypes.windll.user32.MessageBoxW
    start=time.monotonic()
    with (out/'worker.log').open('w') as log:
        worker=subprocess.Popen([sys.executable,'-B','-u','survey320.py','checks','getup','defeated','dodge_miss'],stdout=log,stderr=subprocess.STDOUT)
        while worker.poll() is None:
            progress=target/'progress.log'
            if not progress.exists():progress=target/'mount.json'
            age=time.time()-progress.stat().st_mtime if progress.exists() else time.monotonic()-start
            if age>600:raise TimeoutError('Stalled. Inspect surviving processes before any restart.')
            status(f'chr_pet_s 1/4 OK | watchdog {os.getpid()} | worker {worker.pid} | {time.monotonic()-start:.0f}s\n'+(progress.read_text() if progress.exists() else 'Starting'))
            time.sleep(5)
        if worker.returncode:raise RuntimeError('Replay stopped. See worker.log')
    report(['pair','checks'])
    status('4/4 完成，尚未採用',True)
if __name__=='__main__':
    try:run()
    except BaseException:
        message=traceback.format_exc()
        (out/'failed.txt').write_text(message,encoding='utf8')
        status(message,True)
        ctypes.windll.user32.MessageBoxW(None,message[-450:],'Amemori 320 interrupted',0x10010)
        raise
