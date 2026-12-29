"""Verify focused workers, detect stalls and publish the matched study."""
import os,time,traceback,ctypes,html
import psutil
from report319 import report,room
import sys
suffixes=sys.argv[1:]
if not suffixes or any(not s.isidentifier() for s in suffixes):raise ValueError(suffixes)
target=room.parent/('focus319_'+suffixes[0])
def publish(msg,done=False):
    p=target/'status.tmp'
    p.write_text('<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=10>')+'<h1>雨森 319</h1><pre>'+html.escape(msg)+'</pre><a href="index.html">逐步比較</a>',encoding='utf8')
    p.replace(target/'status.html')
def watch():
    (target/'alert-test.txt').write_text('Failure file writable. Windows alert API resolved '+str(bool(ctypes.windll.user32.MessageBoxW)))
    (target/'watchdog.pid').write_text(str(os.getpid()))
    jobs=['focus319_'+s for s in suffixes]
    while True:
        lines=[]
        for job in jobs:
            folder=room.parent/job
            if (folder/'timing.json').exists():
                lines.append(job+' done')
                continue
            log=folder/'progress.log'
            if not log.exists():log=folder/'mount.json'
            suffix=job.split('_',1)[1]
            workers=[p for p in psutil.process_iter(['cmdline','name']) if p.info['name']=='python.exe' and 'survey319.py' in (p.info['cmdline'] or []) and suffix in p.info['cmdline']]
            if not workers or time.time()-log.stat().st_mtime>600:raise RuntimeError(job+' stopped or stalled')
            lines.append(job+' PID '+str(workers[0].pid)+' '+(log.read_text() if log.suffix=='.log' else 'mounted'))
        publish('\n'.join(lines))
        if all(l.endswith(' done') for l in lines):break
        time.sleep(8)
    report(suffixes)
    publish('四項指定動作比較完成',True)
if __name__=='__main__':
    try:watch()
    except BaseException:
        msg=traceback.format_exc()
        (target/'failed.txt').write_text(msg,encoding='utf8')
        publish(msg,True)
        ctypes.windll.user32.MessageBoxW(None,msg[-500:],'Amemori 319 interrupted',0x10010)
