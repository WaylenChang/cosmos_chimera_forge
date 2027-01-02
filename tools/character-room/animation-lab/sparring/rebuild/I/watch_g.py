"""Detached I workflows. A second process watches the supervisor itself."""
from pathlib import Path
import os,sys,traceback,subprocess,concurrent.futures as cf,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import poles_job as jobs
D=jobs.D=jobs.watch.OUT=jobs.D/'I'
PY=[sys.executable,'-B','-u']
def alert(s):
    jobs.log('FAILED I '+s);jobs.watch.alert('I '+s,False)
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
    jobs.log('I independent supervisor '+str(os.getpid())+' interruption monitor '+str(guard.pid))
    try:
        stems=sys.argv[2:] or jobs.stems+['sword_2h']
        assert set(stems)<=set(jobs.stems+['sword_2h'])
        def batch(task):
            with cf.ThreadPoolExecutor(4) as pool:
                list(pool.map(lambda s:jobs.worker(PY+[str(HERE/(task+'.py')),s]),stems))
        if stage in ('build','all'):batch('build_i')
        if stage in ('repair','final'):batch('repair_i')
        if stage=='support':batch('feet_i')
        if stage=='elbows':
            stems=['axe_2h','axe_hammer_2h']
            with cf.ThreadPoolExecutor(2) as pool:
                list(pool.map(lambda s:jobs.worker(PY+[str(HERE/'elbow_i.py'),s,'--write']),stems))
            batch('audit_i')
        if stage in ('audit','all','verify','final','support'):batch('audit_i')
        if stage in ('player','verify'):jobs.worker(['node',str(HERE/'player.cjs')])
        assert stage in ('build','all','audit','player','verify','repair','final','support','elbows')
        marker.write_text('done');jobs.log('I '+stage+' completed')
    except BaseException:
        marker.write_text('failed');alert(traceback.format_exc());raise
if __name__=='__main__':run()
