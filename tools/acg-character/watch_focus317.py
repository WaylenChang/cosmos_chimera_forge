"""Alert on interruption and generate the comparison once both jobs complete."""
import time,sys,traceback,os,ctypes,html
import psutil

from compare317 import root,groups,report
out=root/'focus317_low'
def publish(lines,done=False):
    page='<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=15>')
    page+='<title>Amemori 317</title><h1>雨森 317</h1><pre>'+html.escape(lines)+'</pre>'
    if (out/'review.html').exists():page+='<a href="review.html">逐步比較</a>'
    temp=out/'status.tmp'
    temp.write_text(page,encoding='utf8')
    temp.replace(out/'status.html')
def alert(msg,test=False):
    (out/('alert-test.txt' if test else 'failed.txt')).write_text(msg,encoding='utf8')
    if not test:
        publish(msg,True)
        ctypes.windll.user32.MessageBoxW(None,msg[-450:], 'Amemori 317 interrupted',0x10010)
def watch():
    alert('Failure channel ready',True)
    (out/'watchdog.pid').write_text(str(os.getpid()))
    workers={}
    for g,pid in zip(groups,sys.argv[1:],strict=True):
        f=root/('focus317_'+g)
        if (f/'timing.json').exists():continue
        worker=psutil.Process(int(pid))
        if 'focus317.py' not in worker.cmdline():raise ValueError(pid)
        workers[f]=worker
    while workers:
        lines=[]
        for f,p in list(workers.items()):
            log=f/'progress.log'
            if (f/'timing.json').exists():del workers[f]
            elif not p.is_running() or time.time()-(log if log.exists() else f/'mount.json').stat().st_mtime>600:
                raise RuntimeError(f.name+' interrupted or stalled. Check child processes.')
            lines.append(f.name+' '+(log.read_text() if log.exists() else '進行中'))
        publish('雨森 317\n'+'\n'.join(lines))
        if workers:time.sleep(8)
    report()
    publish('雨森 317 測試完成 · review.html',True)
if __name__=='__main__':
    try:watch()
    except BaseException:alert(traceback.format_exc())
