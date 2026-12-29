"""One sequential replay queue, supervised independently of the browser."""
import sys,time,os,ctypes,subprocess,traceback,html,json
from survey325 import root,out,ports,verify_live,build
def write(note,done=False):
    tmp=out/'state.tmp'
    tmp.write_text('<meta charset=utf-8>'+('' if done else '<meta http-equiv=refresh content=8>')+'<style>body{background:#18212b;color:#eee;font:18px system-ui;margin:4%}a{color:#9ef}pre{white-space:pre-wrap}</style><h1>雨森 325　裙片重疊與展開</h1><p>R 原版對照　H 最後定位　J 多階段調整</p><pre>'+html.escape(note)+'</pre><a href="index.html">穿戴對照與測量</a>',encoding='utf8')
    tmp.replace(out/'progress.html')
def run():
    start=time.monotonic()
    task=0
    for group in ['squat','checks']:
        for k in ports:
            tag=k+group
            target=root/('focus325_'+tag)
            if target.exists():raise FileExistsError(target)
            verify_live(build(k),ports[k])
            with (out/(tag+'.log')).open('x') as log:
                w=subprocess.Popen([sys.executable,'-B','-u','survey325.py','run',k,group],stdout=log,stderr=subprocess.STDOUT)
                then=time.time()
                while w.poll() is None:
                    progress=target/'progress.log'
                    if time.time()-(progress.stat().st_mtime if progress.exists() else then)>650:raise TimeoutError((tag,w.pid,'Inspect surviving worker'))
                    detail=progress.read_text() if progress.exists() else ('已穿戴' if (target/'mount.json').exists() else '載入中')
                    write(f'{task}/6　{tag}　{time.monotonic()-start:.0f} s　worker {w.pid}　watchdog {os.getpid()}\n{detail}')
                    time.sleep(4)
                if w.returncode:raise RuntimeError(tag+' stopped. See '+tag+'.log')
            subprocess.run([sys.executable,'-B','report325.py'],check=True)
            task+=1
    write(f'6/6　完成　{time.monotonic()-start:.0f} s　待目視確認，尚未採用',True)
def guard():
    alert=ctypes.windll.user32.MessageBoxW
    (out/'alarm.txt').write_text('Windows desktop alert resolved. Independent queue guard '+str(os.getpid()))
    try:
        child=subprocess.Popen([sys.executable,'-B','-u','watch325.py','queue'])
        while child.poll() is None:
            page=out/'progress.html'
            if page.exists() and time.time()-page.stat().st_mtime>180:raise TimeoutError('Monitor stalled. Inspect '+str(child.pid))
            time.sleep(6)
        if child.returncode:raise RuntimeError('Interrupted. See queue.log and latest replay log.')
    except BaseException:
        msg=traceback.format_exc()
        (out/'failed.txt').write_text(msg)
        write(msg,True)
        alert(None,msg[-450:],'Amemori 325 interrupted',0x10010)
        raise
if __name__=='__main__':
    if len(sys.argv)>1:run()
    else:guard()
