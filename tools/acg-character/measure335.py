"""Measure current-frame sleeve concurrency, including copy and join costs."""
import ctypes
import sys
import traceback
from audit332 import audit
from measure328 import read, report, run
from measure330 import supervise
from measure332 import native_pair, wait_for_browser
from perf335 import room,release
from pixels328 import compare


def check(start,end,ticks):
    delta={k:round(end[k]-start.get(k,0),4) for k in end}
    print('Sleeve worker',delta)
    release.require(delta['launched']==ticks and delta['completed']+delta['fallback']==ticks,
                    'Wrong sleeve ticket count')
    release.require(delta['stalled']==0 and delta['completed']>0,'Worker inactive')
    release.require(delta['fold']>0 and delta['shell']>0,'Worker solver inactive')
    print('Mean ms per dispatched sleeve', {k:round(delta[k]/ticks,2) for k in ('copy','work','join')})


def worker(room=room,lanes=1):
    wait_for_browser('measure332.py' if lanes==1 else 'measure335.py')
    release.verify(live=True)
    def verify_native():
        print('Comparing current-frame jobs at native resolution')
        a,b=native_pair(room)
        check(a['worker'],b['worker'],lanes*len(b['snapshots']))
    if room.name!='perf338':
        verify_native()
    print('Independent unmodified player capture')
    test=run(True,True,room,True)
    compare(release.DEST/'match1798160484936589300',test)
    trials=[]
    for i,candidate in enumerate((True,False,False,True),1):
        print('Live trial',i,'of 4',room.name if candidate else release.DEST.name)
        folder=run(candidate,False,room,True)
        result=read(folder,'result')
        if candidate:
            marks=result['marks']
            check(marks[0]['worker'],marks[-1]['worker'],lanes*(len(marks)-1))
        trials.append(folder)
        report([folder])
    passed=audit(trials)
    print('Sustained playback gate:',passed)
    if room.name=='perf338':
        verify_native()


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Amemori 335 test interrupted',0x30)
            raise
