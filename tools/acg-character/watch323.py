"""Sequential capture in the existing CDP session with a desktop failure alarm."""
import os,time,ctypes,subprocess,sys,traceback,html
from survey323 import root,ports,build
from urllib.request import urlopen
out=root/'review323abc'
def status(note,finished=False):
    tmp=out/'status.tmp'
    tmp.write_text('<meta charset=utf-8>'+('' if finished else '<meta http-equiv=refresh content=8>')+'<h1>雨森 323</h1><pre>'+html.escape(note)+'</pre><a href="index.html">比較紀錄</a>',encoding='utf8')
    tmp.replace(out/'status.html')
def run():
    alert=ctypes.windll.user32.MessageBoxW
    (out/'alarm.txt').write_text('Desktop alarm resolved and status writable')
    for i,k in enumerate('CAB'):
        status('Preparing '+k)
        if k!='C':
            room=build(k,True)
            with (out/(k+'.err')).open('w') as err:
                srv=subprocess.Popen([sys.executable,'-B','survey323.py','serve',k],stderr=err)
            time.sleep(6)
            if srv.poll()!=None:raise RuntimeError(k+' server')
        else:room=build(k)
        for f in ['studio.js','amemori_sumiha.glb']:
            if urlopen(f'http://127.0.0.1:{ports[k]}/'+f.replace('.glb','-astra_fit.glb'),timeout=30).read()!=(room/f).read_bytes():raise ValueError(f)
        start=time.monotonic()
        with (out/(k+'.log')).open('w') as log:
            w=subprocess.Popen([sys.executable,'-B','-u','survey323.py','run',k,'squat','pet_s'],stdout=log,stderr=subprocess.STDOUT)
            while w.poll() is None:
                elapsed=time.monotonic()-start
                if elapsed>650:raise TimeoutError('Inspect surviving worker '+str(w.pid))
                mounted=(root/('focus323_'+k+'squat')/'mount.json').exists()
                status(f'{i}/3  {k}  pet_s  {elapsed:.0f}s  mounted={mounted}  watchdog={os.getpid()} worker={w.pid}')
                time.sleep(4)
            if w.returncode:raise RuntimeError(k+' replay stopped. See '+k+'.log')
        subprocess.run([sys.executable,'-B','report323.py'],check=True)
    status('3/3 慢蹲完成，待視覺檢查',True)
if __name__=='__main__':
    out.mkdir()
    try:run()
    except BaseException:
        msg=traceback.format_exc()
        (out/'failed.txt').write_text(msg)
        status(msg,True)
        ctypes.windll.user32.MessageBoxW(None,msg[-450:],'Amemori 323 interrupted',0x10010)
        raise
