"""Check the paired 63c/64a playback and alert on a failed or stalled scan."""
import os, subprocess, time, traceback
import watch_hang61 as review
from motion64 import control, dest

review.root = dest
review.variant = dest.name

def run():
    with (dest/'worker.log').open('x') as log:
        worker = subprocess.Popen(['node',str(dest/'audit.cjs'),'detail','roen','yeh_chengxi','amemori_sumiha'],
            stdout=log, stderr=subprocess.STDOUT, env=dict(os.environ,OUT='review'),creationflags=subprocess.CREATE_NO_WINDOW)
        (dest/'worker.pid').write_text(str(worker.pid))
        previous = [0,0]
        ticks = [time.monotonic()]*2
        while True:
            a,b = review.ledger(control),review.ledger(dest)
            for i,rows in enumerate([a,b]):
                if len(rows)!=previous[i]:
                    ticks[i]=time.monotonic()
                    previous[i]=len(rows)
                if set(rows)!=review.expected and time.monotonic()-ticks[i]>420:
                    raise TimeoutError(str([control,dest][i])+' stalled')
            code=worker.poll()
            if code is not None and (code or set(b)!=review.expected):
                raise RuntimeError(f'Worker exited {code}. See {dest}/worker.log')
            done=code==0 and set(a)==review.expected
            if done:
                review.check(control)
                review.check(dest)
                for key,row in b.items():
                    if not row['peaks'] or max(row['peaks'].values())<=0:
                        raise ValueError(key)
            review.publish('Sampling complete' if done else 'Running',a,b)
            if done:return
            time.sleep(8)

if __name__=='__main__':
    try:
        run()
    except BaseException:
        error=traceback.format_exc()
        try:review.publish('Stopped · see failure.log',review.ledger(control),review.ledger(dest))
        finally:review.alert(error)
        raise
