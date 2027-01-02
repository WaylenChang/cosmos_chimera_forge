"""Bounded G workers and independent interruption notification on Windows."""
import concurrent.futures as cf
from pathlib import Path
import sys,os,traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import poles_job as jobs
jobs.D=jobs.watch.OUT=jobs.D/'G'
PY=[sys.executable,'-B','-u']
def run(cmd):
    jobs.worker(cmd)
def batch(stage):
    args=sys.argv[2:] or jobs.stems[2:]
    assert set(args)<=set(jobs.stems[2:])
    with cf.ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda s:run(PY+[str(HERE/'study.py'),stage,s]),args))
def main():
    stage=jobs.stage
    if stage=='self-test':
        jobs.main()
        assert 'exit 7' in (jobs.D/'alert-test.txt').read_text()
        return
    jobs.log('G supervisor '+str(os.getpid()))
    if stage=='track':
        run([str(jobs.ROOT/'.local/pose-lab/env/Scripts/python.exe'),'-B','-u',str(HERE/'track.py')])
    elif stage in ['draft','refine','audit']:
        batch(stage)
    elif stage in ('study','verify','finish'):
        def validate():
            batch('audit')
        def mounted():
            for case in ['play','test','solo','fx','review','links']:
                run(['node',str(HERE/(case+'.cjs')),'sourceG'])
        if stage=='study':
            batch('draft')
            run(['node',str(HERE/'play.cjs'),'draftG'])
        if stage in ('study','finish'):
            batch('refine')
        with cf.ThreadPoolExecutor(2) as pool:
            tasks=[pool.submit(f) for f in (validate,mounted)]
            for task in tasks:task.result()
        run(PY+[str(HERE/'report.py')])
        run(['node',str(HERE/'index_test.cjs')])
        run(PY+[str(HERE/'check_g.py'),'--live'])
    else:raise ValueError(stage)
    jobs.log('G '+stage+' completed')
if __name__=='__main__':
    try:main()
    except BaseException:
        msg='G '+jobs.stage+' interrupted '+traceback.format_exc()
        jobs.log('FAILED '+msg)
        jobs.watch.alert(msg,False)
        raise

