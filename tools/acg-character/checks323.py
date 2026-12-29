"""Focused validation after the three slow holds. Never rerun completed captures."""
import sys,subprocess,os,time,traceback,ctypes,json,html
from survey323 import root,ports,build,base,capture,probe,audit
out=root/'review323abc'
def replay(k):
    room,port=(base.room,19123) if k=='322' else (build(k),ports[k])
    def instrument():
        p=probe()
        return base.change(p,'for(const t of times){',"if(c.name==='chr_idle')times.length=3;for(const t of times){")
    capture.probe.source.probe=instrument
    p=capture.probe
    p.groups['standing']={'idle':[1]}
    schedule=p.schedule
    def plan(names):
        seq=schedule(names)
        if seq[0][1]!='chr_idle':raise ValueError(seq)
        seq[0][3]=3
        return seq
    p.schedule=plan
    p.run(room,port,k+'checks323',['idle']+([] if k=='322' else ['getup','defeated','dodge_miss']))

def write(note,end=False):
    tmp=out/'progress.tmp'
    tmp.write_text('<meta charset=utf-8>'+('' if end else '<meta http-equiv=refresh content=8>')+'<style>body{background:#18212b;color:#eee;font:18px system-ui;margin:4%}a{color:#9ef}</style><h1>雨森 323　版型比較</h1><pre>'+html.escape(note)+'</pre><a href="index.html">慢蹲對照</a>　<a href="checks.html">站姿與動作對照</a>',encoding='utf8')
    tmp.replace(out/'progress.html')
def supervise():
    import psutil
    first=psutil.Process(int(sys.argv[1]))
    if 'watch323.py' not in first.cmdline():raise ValueError(first)
    start=time.monotonic()
    while True:
        status=out/'status.html'
        s=status.read_text(encoding='utf8').split('<pre>')[1].split('</pre>')[0]
        if s.startswith('3/3'):break
        if not first.is_running() or (out/'failed.txt').exists() or time.time()-status.stat().st_mtime>120:raise RuntimeError('Squat monitor stopped. See status.html')
        write(f'慢蹲　{s}  supervisor={os.getpid()}')
        time.sleep(6)
    for i,k in enumerate(['322','C','A','B']):
        folder=root/('focus'+('322' if k=='322' else '323')+'_'+k+'checks323')
        if folder.exists():raise FileExistsError(folder)
        with (out/(k+'checks.log')).open('w') as log:
            w=subprocess.Popen([sys.executable,'-B','-u','checks323.py','run',k],stdout=log,stderr=subprocess.STDOUT)
            then=time.time()
            while w.poll() is None:
                progress=folder/'progress.log'
                if time.time()-(progress.stat().st_mtime if progress.exists() else then)>650:raise TimeoutError(w.pid)
                write(f'慢蹲 3/3　站姿與動作 {i}/4　{k}　worker={w.pid}　{time.time()-then:.0f}s\n'+(progress.read_text() if progress.exists() else 'Loading'))
                time.sleep(5)
            if w.returncode:raise RuntimeError(k+' see checks.log')
        subprocess.run([sys.executable,'-B','compare323.py'],check=True)
    write(f'完成　{time.monotonic()-start:.0f}s　待目視確認，未採用',True)

if __name__=='__main__':
    if sys.argv[1]=='run':replay(sys.argv[2])
    else:
        try:supervise()
        except BaseException:
            msg=traceback.format_exc()
            (out/'interrupted.txt').write_text(msg)
            write(msg,True)
            ctypes.windll.user32.MessageBoxW(None,msg[-450:],'Amemori 323 checks interrupted',0x10010)
            raise
