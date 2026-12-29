"""Verify focused workers, detect stalls and publish the matched study."""
import os,time,traceback,ctypes,html
import psutil
from report318 import report,room
import sys
continuation='--continuation' in sys.argv
target=room.parent/('focus318_reach' if continuation else 'focus318_slide')
def publish(msg,done=False):
    p=target/'status.tmp'
    p.write_text('<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=10>')+'<h1>雨森 318</h1><pre>'+html.escape(msg)+'</pre><a href="review.html">逐步比較</a>',encoding='utf8')
    p.replace(target/'status.html')
def watch():
    (target/'alert-test.txt').write_text('Failure file writable. Windows alert API resolved '+str(bool(ctypes.windll.user32.MessageBoxW)))
    (target/'watchdog.pid').write_text(str(os.getpid()))
    jobs=['focus318_reach','focus318_layers','focus318_control'] if continuation else ['focus317_reference_rest','focus318_bend','focus318_fall']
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
            workers=[p for p in psutil.process_iter(['cmdline','name']) if p.info['name']=='python.exe' and ('continuation318.py' if continuation else 'focus318.py') in (p.info['cmdline'] or []) and suffix in p.info['cmdline']]
            if not workers or time.time()-log.stat().st_mtime>600:raise RuntimeError(job+' stopped or stalled')
            lines.append(job+' PID '+str(workers[0].pid)+' '+(log.read_text() if log.suffix=='.log' else 'mounted'))
        publish('\n'.join(lines))
        if all(l.endswith(' done') for l in lines):break
        time.sleep(8)
    report(['reach','layers','control'] if continuation else ['slide','bend','fall'])
    publish('四項指定動作比較完成',True)
if __name__=='__main__':
    try:watch()
    except BaseException:
        msg=traceback.format_exc()
        (target/'failed.txt').write_text(msg,encoding='utf8')
        publish(msg,True)
        ctypes.windll.user32.MessageBoxW(None,msg[-500:],'Amemori 318 interrupted',0x10010)
