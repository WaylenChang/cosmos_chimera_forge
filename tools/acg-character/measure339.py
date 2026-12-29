"""Measure the current-frame batch barrier independently of native parity."""
import ctypes
import sys
import traceback
from audit332 import audit
from measure328 import read, report, run
from measure330 import supervise
from measure332 import native_pair,wait_for_browser
from measure335 import check
from perf339 import room,release
from pixels328 import compare


def panel_check(start,end,ticks):
    delta={k:round(end[k]-start[k],4) for k in end}
    release.require(delta['remote']>0 and delta['batches']>=ticks,'No panel parallelism')
    release.require(not delta['stalled'] and not delta['fallback'],'Panel fallback or stall')
    if 'fourth406' in end:
        release.require(min(delta['fourth406'],delta['fifth406'])>0,'Extra panel lanes inactive')
    print('Panel totals',delta)
    print('Panel ms per step',{k:round(delta[k]/ticks,3) for k in ('join','copy','work')})


def worker(folder):
    wait_for_browser('measure338.py')
    release.verify(live=True)
    print('Native comparison at original canvas resolution')
    a,b=native_pair(folder)
    n=len(b['snapshots'])
    check(a['worker'],b['worker'],2*n)
    panel_check(a['finish'],b['finish'],n)
    print('Independent player capture')
    test=run(True,True,folder,True)
    compare(release.DEST/'match1798160484936589300',test)
    trials=[]
    for i,candidate in enumerate((True,False,False,True),1):
        print('Live trial',i,'of 4',folder.name if candidate else release.DEST.name)
        trial=run(candidate,False,folder,True)
        trials.append(trial)
        report([trial])
        if candidate:
            marks=read(trial,'result')['marks']
            panel_check(marks[0]['finish'],marks[-1]['finish'],len(marks)-1)
            check(marks[0]['worker'],marks[-1]['worker'],2*(len(marks)-1))
    print('Sustained playback gate:',audit(trials))


def main(folder,script):
    if '--worker' in sys.argv:
        worker(folder)
    else:
        try:
            supervise(folder,script,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),folder.name+' interrupted',0x30)
            raise


if __name__=='__main__':
    main(room,__file__)
