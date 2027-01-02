"""Detached SingleAE workflows. A second process watches the supervisor itself."""
from pathlib import Path
import os,sys,traceback,subprocess,concurrent.futures as cf,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import poles_job as jobs
D=jobs.D=jobs.watch.OUT=jobs.D.parent/'SingleAE'
PY=[sys.executable,'-B','-u']
def alert(s):
    jobs.log('FAILED SingleAE '+s);jobs.watch.alert('SingleAE '+s,False)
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
    jobs.log('SingleAE independent supervisor '+str(os.getpid())+' interruption monitor '+str(guard.pid))
    try:
        assert stage in ('build','audit','check')
        stems=sys.argv[2:] or 'dual dagger_wand_1h sword_1h sword_shield_guard axe_1h'.split()
        def task(s):
            for script in (['build','audit'] if stage=='check' else [stage]):
                jobs.worker(PY+[str(HERE/(script+'_ae.py')),s])
        failed=[]
        with cf.ThreadPoolExecutor(3) as pool:
            for job in cf.as_completed([pool.submit(task,s) for s in stems]):
                if job.exception():failed.append(job.exception());alert(str(job.exception()))
            if failed:raise failed[0]
            # Check all terminal receipts before publishing success.
            for name in stems:
                if stage!='build' and not (D/(name+'.json')).exists():raise RuntimeError(name+' missing audit')
        marker.write_text('done');jobs.log('SingleAE '+stage+' completed')
    except BaseException:
        marker.write_text('failed');alert(traceback.format_exc());raise
if __name__=='__main__':run()


