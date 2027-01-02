"""Detached supervisor for the two-handed banks. Run self-test, A, B and audit separately."""
import sys,os,subprocess,time,traceback,threading,concurrent.futures,json
from pathlib import Path
import watch
ROOT=watch.ROOT
HERE=watch.HERE
D=watch.OUT/'poles'
stems='axe_hammer_2h axe_2h spear_2h banner_2h staff_2h scythe'.split()
stage=sys.argv[1]
watch.OUT=D
guard=threading.Lock()
def log(line):
    with guard:
        watch.note('Poles '+stage+' '+line)
        with (D/'progress.log').open('a',encoding='utf8') as f:
            print(time.strftime('%Y-%m-%d %H:%M:%S'),stage,line,file=f,flush=True)
def worker(cmd):
    p=subprocess.Popen(cmd,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
        creationflags=subprocess.CREATE_NO_WINDOW,env={**os.environ,'PYTHONIOENCODING':'utf8',
        'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1'},text=True,encoding='utf8',errors='replace')
    log('worker '+str(p.pid)+' '+str(cmd[-1]))
    last=[time.monotonic()]
    def read():
        for line in p.stdout:
            last[0]=time.monotonic()
            log(str(p.pid)+' '+line.rstrip())
    t=threading.Thread(target=read,daemon=True)
    t.start()
    while p.poll() is None:
        if time.monotonic()-last[0]>240:
            p.kill();p.wait()
            raise TimeoutError(str(p.pid)+' no progress in 240 s')
        time.sleep(.5)
    t.join(4)
    if p.returncode:raise RuntimeError('worker '+str(p.pid)+' exit '+str(p.returncode))
def main():
    D.mkdir(exist_ok=True,parents=True)
    log('watchdog '+str(os.getpid()))
    test=stage=='self-test'
    try:
        if test:worker([sys.executable,'-c','raise SystemExit(7)'])
        else:
            script={'A':'poles.py','B':'poles_refine.py','balance':'poles_balance.py','clearance':'poles_clearance.py','measure':'poles_audit.py','audit':'poles_audit.py'}[stage]
            def execute(stem):
                try:worker([sys.executable,'-B','-u',str(HERE/script),stem])
                except BaseException:
                    log('FAILED '+stem+' '+traceback.format_exc())
                    watch.alert('Poles '+stage+' '+stem+' failed. '+traceback.format_exc(),False)
                    raise
            with concurrent.futures.ThreadPoolExecutor(3) as pool:
                list(pool.map(execute,sys.argv[2:] or stems))
            if stage in ('B','clearance','balance'):
                with concurrent.futures.ThreadPoolExecutor(3) as pool:
                    script='poles_audit.py'
                    log('Reopening and measuring exported B banks')
                    list(pool.map(execute,sys.argv[2:] or stems))
            if stage=='A':
                worker(['node',str(HERE/'poles_play.cjs'),'A'])
            if stage in ('audit','clearance','balance'):
                worker(['node',str(HERE/'poles_test.cjs'),'B'])
                worker([sys.executable,'-B','-u',str(HERE/'poles_pack.py'),'pack'])
            if stage=='balance':worker([sys.executable,'-B','-u',str(HERE/'poles_report.py'),'report'])
            log('completed')
    except BaseException:
        msg=traceback.format_exc()
        if test and 'exit 7' in msg:
            watch.alert(msg,True)
            log('self-test recorded exit 7 and alert-test.txt')
            return
        log('FAILED '+msg)
        if 'worker ' not in msg or 'execute' not in msg:watch.alert(msg,False)
        raise
if __name__=='__main__':main()
