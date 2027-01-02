"""Independent supervised builds for the source-driven F study."""
import concurrent.futures
import os,sys,traceback
import poles_job as jobs
jobs.D=jobs.watch.OUT=jobs.D/'F'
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
    elif jobs.stage in ('study','bend','check-ui'):
        # A new process for each phase keeps source caches and receipts separate.
        def build(stage):
            targets=['staff_2h','spear_2h'] if jobs.stage=='bend' and stage in ['B','audit'] else []
            execute(py+[str(jobs.HERE/'poles_f_job.py'),stage]+targets)
        def browser(name,*args):
            execute(['node',str(jobs.HERE/name),*args])
        if jobs.stage!='check-ui':
            if jobs.stage=='study':
                build('A')
                browser('poles_f_play.cjs','draftF')
            build('B')
            with concurrent.futures.ThreadPoolExecutor(2) as pool:
                audit=pool.submit(build,'audit')
                ui=pool.submit(build,'check-ui')
                for task in (audit,ui):task.result()
        else:
            browser('poles_f_play.cjs','sourceF')
            for name in ['film','test','fx','solo','controls','focus','compat']:
                jobs.log('Testing '+name)
                browser('poles_e_'+name+'.cjs','--study-f')
            browser('poles_f_earlier.cjs')
        jobs.log('F completed')
    else:
        jobs.log('F watchdog '+str(os.getpid()))
        assert jobs.stage in ('A','B','audit')
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda s:execute(py+[str(jobs.HERE/'poles_f.py'),jobs.stage,s]),sys.argv[2:] or jobs.stems[2:]))
        jobs.log('F completed')

