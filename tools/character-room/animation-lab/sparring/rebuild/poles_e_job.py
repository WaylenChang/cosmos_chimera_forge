"""Independent supervised builds for the source-driven E study."""
import concurrent.futures
import os,sys,traceback
import poles_job as jobs
jobs.D=jobs.watch.OUT=jobs.D/'E'
jobs.D.mkdir(exist_ok=True)
def execute(cmd):
    try:jobs.worker(cmd)
    except BaseException:
        reason='Source study interrupted '+str(cmd[-1])+' '+traceback.format_exc()
        jobs.log('FAILED '+reason)
        jobs.watch.alert(reason,False)
        raise
if __name__=='__main__':
    py=[sys.executable,'-B','-u']
    if jobs.stage=='self-test':
        jobs.main()
        assert 'exit 7' in (jobs.D/'alert-test.txt').read_text(encoding='utf8')
    else:
        jobs.log('E watchdog '+str(os.getpid()))
        if jobs.stage=='extract':
            execute([str(jobs.D.parents[2]/'pose-lab/env/Scripts/python.exe'),'-B','-u',str(jobs.HERE/'poles_e_video.py')])
        else:
            assert jobs.stage in ('A','B','audit')
            with concurrent.futures.ThreadPoolExecutor(4) as pool:
                list(pool.map(lambda s:execute(py+[str(jobs.HERE/'poles_e.py'),jobs.stage,s]),sys.argv[2:] or jobs.stems[2:]))
        jobs.log('E completed')

