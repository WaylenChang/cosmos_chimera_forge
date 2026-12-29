"""Supervise four unprofiled live trials and a separate deterministic check."""
import ctypes
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from measure328 import read, report, run
from perf330 import release, room
from pixels328 import compare


def worker():
    release.verify(live=True)
    trials=[]
    for i,candidate in enumerate((True,False,False,True),1):
        print(time.ctime(),i,'of 4',room.name if candidate else release.DEST.name)
        folder=run(candidate,False,room,True)
        result=read(folder,'result')
        if candidate:
            for key in ('strip','fold'):
                stats=result[key]
                print(key,stats)
                release.require(stats['jobs']>0 and stats['fallback']==0,key)
        trials.append(folder)
        report([folder])
    report(trials)
    print('Separate unmodified parity capture')
    test=run(True,True,room,True)
    ref=release.DEST/'match1798160484936589300'
    compare(ref,test)
    a,b=read(ref,'result'),read(test,'result')
    print('Snapshots matched',len(a['snapshots']),'exact scaled images',sum(x==y for x,y in zip(a['images'],b['images'])))
    print('Measurements complete. Review pixel evidence and live gate separately.')


def supervise(room=room,script=__file__,timeout=1500):
    log=room/('status'+str(time.time_ns())+'.log')
    print(log,flush=True)
    # A child process and watchdog share the log. Keep the parent from
    # overwriting child output when their Windows file offsets diverge.
    log.touch(exist_ok=False)
    with log.open('a',encoding='utf8') as stream:
        child=subprocess.Popen([sys.executable,'-B','-u',str(Path(script).resolve()),'--worker'],
            stdout=stream,stderr=subprocess.STDOUT)
        start=time.monotonic()
        while True:
            try:
                status=child.wait(timeout=30)
                break
            except subprocess.TimeoutExpired:
                print(time.ctime(),'PID',child.pid,'running',round(time.monotonic()-start),'s',file=stream,flush=True)
                if time.monotonic()-start>timeout:
                    raise RuntimeError('Overrun. Check worker and Node child before retrying.')
        if status:
            raise RuntimeError(f'Worker {child.pid} exited with code {status}. See {log}')


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise()
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Amemori 330 test interrupted',0x30)
            raise
