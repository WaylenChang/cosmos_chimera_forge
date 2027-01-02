"""Detached J workflows. A second process watches the supervisor itself."""
from pathlib import Path
import os,sys,traceback,subprocess,concurrent.futures as cf,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import poles_job as jobs
D=jobs.D=jobs.watch.OUT=jobs.D/'J'
PY=[sys.executable,'-B','-u']
def alert(s):
    jobs.log('FAILED J '+s);jobs.watch.alert('J '+s,False)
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
    jobs.log('J independent supervisor '+str(os.getpid())+' interruption monitor '+str(guard.pid))
    try:
        stems=sys.argv[2:] or jobs.stems+['sword_2h']
        assert set(stems)<=set(jobs.stems+['sword_2h'])
        def batch(task):
            with cf.ThreadPoolExecutor(4) as pool:
                list(pool.map(lambda s:jobs.worker(PY+[str(HERE/(task+'.py')),s]),stems))
        if stage in ('build','all'):batch('build_j')
        if stage=='refine':batch('refine_j')
        if stage=='finish':batch('finish_j')
        if stage=='contact':batch('contact_j')
        if stage in ('audit','all','refine','finish','contact'):batch('audit_j')
        if stage=='screen':jobs.worker(PY+[str(HERE/'arm_screen.py')])
        if stage=='brake':
            assert stems==['sword_2h']
            batch('brake_j')
            with cf.ThreadPoolExecutor(3) as pool:
                audit=pool.submit(batch,'audit_j')
                screen=pool.submit(jobs.worker,PY+[str(HERE/'arm_screen.py')])
                for task in ['player','replay','strips']:
                    jobs.worker(['node',str(HERE/(task+'.cjs'))]+(stems if task!='replay' else []))
                audit.result();screen.result()
        if stage=='room':
            for task in ['player','replay','continuous','review','strips','detail']:
                jobs.worker(['node',str(HERE/(task+'.cjs'))]+(stems if task=='strips' else []))
        assert stage in ('build','all','audit','room','screen','refine','finish','contact','brake')
        marker.write_text('done');jobs.log('J '+stage+' completed')
    except BaseException:
        marker.write_text('failed');alert(traceback.format_exc());raise
if __name__=='__main__':run()
