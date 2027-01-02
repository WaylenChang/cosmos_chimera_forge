"""Supervise the D work separately from the A/B receipts and existing lab."""
import poles_job as jobs
import concurrent.futures
import traceback
import sys, os
jobs.D=jobs.watch.OUT=jobs.D/'D'
jobs.D.mkdir(parents=True,exist_ok=True)
if __name__=='__main__':
    if jobs.stage=='self-test':
        jobs.main()
        assert 'exit 7' in (jobs.D/'alert-test.txt').read_text(encoding='utf8')
    else:
        def process(stem):
            try:
                jobs.worker([sys.executable,'-B','-u',str(jobs.HERE/'poles_d.py'),jobs.stage,stem])
            except BaseException:
                reason=stem+' failed or interrupted. '+traceback.format_exc()
                jobs.log('FAILED '+reason)
                jobs.watch.alert(reason,False)
                raise
        jobs.log('D watchdog '+str(os.getpid()))
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(process,sys.argv[2:] or jobs.stems[2:]))
        jobs.log('D completed')

