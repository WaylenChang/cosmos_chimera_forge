"""Supervise the C work separately from the A/B receipts and existing lab."""
import poles_job as jobs
import concurrent.futures
import traceback
import sys, os
jobs.D=jobs.watch.OUT=jobs.D/'C'
jobs.D.mkdir(parents=True,exist_ok=True)
if __name__=='__main__':
    if jobs.stage=='self-test':
        jobs.main()
        assert 'exit 7' in (jobs.D/'alert-test.txt').read_text(encoding='utf8')
    else:
        def process(stem):
            try:
                script=['poles_c_wrist.py'] if jobs.stage in ('wrist','twist') else ['poles_c.py',jobs.stage]
                jobs.worker([sys.executable,'-B','-u',str(jobs.HERE/script[0]),*script[1:],stem,*(['twist'] if jobs.stage=='twist' else [])])
            except BaseException:
                reason=stem+' failed or interrupted. '+traceback.format_exc()
                jobs.log('FAILED '+reason)
                jobs.watch.alert(reason,False)
                raise
        jobs.log('C watchdog '+str(os.getpid()))
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(process,sys.argv[2:] or jobs.stems))
        jobs.log('C completed')

