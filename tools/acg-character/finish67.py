"""Supervise an already launched local report and check for incomplete rows."""
import sys,time,ctypes,subprocess,traceback
from pathlib import Path
from walk67 import BASE
import watch_hang61 as watch

tag=sys.argv[1]
if tag not in ('67c','67d'):raise ValueError(tag)
root=BASE/('hang61walk'+tag)
watch.root=root
watch.variant=tag
kernel=ctypes.WinDLL('kernel32',use_last_error=True)
kernel.OpenProcess.restype=ctypes.c_void_p
def supervise():
    jobs={name:int(pid) for name,pid in (arg.split('=',1) for arg in sys.argv[2:])}
    if set(jobs)!={'amemori_sumiha','roen','yeh_chengxi','dense'}:raise ValueError(jobs)
    handles={k:kernel.OpenProcess(0x100000,False,pid) for k,pid in jobs.items()}
    previous=None
    while True:
        states=[]
        for name,h in handles.items():
            expected=4 if name=='dense' else 2
            path=root/name/'rows.jsonl'
            count=path.read_bytes().count(b'\n') if path.exists() else 0
            running=h and kernel.WaitForSingleObject(ctypes.c_void_p(h),0)==258
            if (root/(name+'.err')).stat().st_size or (not running and count!=expected):
                raise RuntimeError(name+' stopped. Check '+str(root))
            states.append((name,count,expected,bool(running)))
        if previous!=states:
            previous=states;stamp=time.monotonic()
        if time.monotonic()-stamp>360:raise TimeoutError(str(states))
        (root/'status.txt').write_text(time.ctime()+'\n'+repr(states),encoding='utf8')
        if not any(s[-1] for s in states):break
        time.sleep(5)
    subprocess.run([sys.executable,'-B',Path(__file__).with_name('report67.py'),tag],check=True)
    (root/'status.txt').write_text('Complete '+time.ctime(),encoding='utf8')

if __name__=='__main__':
    try:supervise()
    except BaseException:
        watch.alert(traceback.format_exc())
        raise
