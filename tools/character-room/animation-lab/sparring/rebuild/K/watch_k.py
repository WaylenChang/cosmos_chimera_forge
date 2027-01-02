"""Detached K workflows. A second process watches the supervisor itself."""
from pathlib import Path
import os,sys,traceback,subprocess,concurrent.futures as cf,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import poles_job as jobs
D=jobs.D=jobs.watch.OUT=jobs.D/'K'
PY=[sys.executable,'-B','-u']
def alert(s):
    jobs.log('FAILED K '+s);jobs.watch.alert('K '+s,False)
def supervise(pid,marker):
    import ctypes
    k=ctypes.WinDLL('kernel32')
    k.OpenProcess.restype=ctypes.c_void_p
    handle=k.OpenProcess(0x100000,False,pid)
    if handle:
        k.WaitForSingleObject(ctypes.c_void_p(handle),0xffffffff)
        k.CloseHandle(ctypes.c_void_p(handle))
    if not marker.is_file():alert('supervisor interrupted '+str(pid))
def run():
    stage=jobs.stage
    if stage=='self-test':jobs.main();return
    if stage=='watch':supervise(int(sys.argv[2]),Path(sys.argv[3]));return
    marker=D/('job-'+str(os.getpid())+'-'+str(time.time_ns())+'.txt')
    guard=subprocess.Popen(PY+[str(Path(__file__).resolve()),'watch',str(os.getpid()),str(marker)],creationflags=subprocess.CREATE_NO_WINDOW)
    jobs.log('K independent supervisor '+str(os.getpid())+' interruption monitor '+str(guard.pid))
    try:
        stems=sys.argv[2:] or jobs.stems+['sword_2h']
        assert set(stems)<=set(jobs.stems+['sword_2h'])
        def batch(task):
            with cf.ThreadPoolExecutor(4) as pool:
                list(pool.map(lambda s:jobs.worker(PY+[str(HERE/(task+'.py')),s]),stems))
        if stage=='sword':
            assert stems==['sword_2h']
            batch('build_k')
            with cf.ThreadPoolExecutor(2) as pool:
                audit=pool.submit(batch,'audit_k')
                jobs.worker(PY+[str(HERE/'arm_screen.py')])
                audit.result()
        if stage=='build':batch('build_k')
        if stage=='audit':batch('audit_k')
        if stage=='screen':jobs.worker(PY+[str(HERE/'arm_screen.py')])
        if stage=='final':
            batch('build_k')
            with cf.ThreadPoolExecutor(3) as pool:
                receipts=pool.submit(batch,'audit_k')
                screen=pool.submit(jobs.worker,PY+[str(HERE/'arm_screen.py')])
                def tracks():
                    for script in ['locked_k.py','trace_k.py']:
                        jobs.worker(PY+[str(HERE/script)])
                raw=pool.submit(tracks)
                for task in [receipts,screen,raw]:task.result()
        if stage in ('final','room'):
            for task in ['player','continuous','replay','frames']:
                jobs.worker(['node',str(HERE/(task+'.cjs'))])
        assert stage in ('build','audit','room','screen','sword','final')
        marker.write_text('done');jobs.log('K '+stage+' completed')
    except BaseException:
        marker.write_text('failed');alert(traceback.format_exc());raise
if __name__=='__main__':run()
