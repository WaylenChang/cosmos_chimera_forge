"""Locate draw contributions at the recurring MSAA sample. Diagnostic only."""
import ctypes
import sys
import traceback
from functools import partial
from measure328 import run,read
from measure330 import supervise
from measure332 import wait_for_browser
from paired329 import paired
from perf380 import room,release


def worker():
    wait_for_browser('measure387.py',independent=True)
    release.verify(live=True)
    path=run(True,True,room,True,partial(paired,native=True,trace=True))
    a,b=read(path,'base'),read(path,'result')
    release.require(len(a['snapshots'])==24 and a['snapshots']==b['snapshots'],'Pose mismatch')
    release.require(all(not x['jobs'] for x in a['jobs']) and all(x['jobs'] for x in b['jobs']),'Missing controls')
    for index,clip,step in [(17,'chr_run',4),(21,'chr_walk',1)]:
        state=a['snapshots'][index]
        release.require((state['clip'],state['j'])==(clip,step),'Wrong frame')
        for label,d in [('326',a),('380',b)]:
            events=d['draw'][index]['coverage']
            release.require(events and events[-1]['to']==','.join(map(str,d['raw'][index])),'Incomplete trace')
            print(label,clip,step,[(e['at'],e['mesh'],e['material'],e['from'],e['to']) for e in events])
        print('Equal draw contributions',a['draw'][index]==b['draw'][index])
    print('Changed PNGs',[i for i in range(24) if a['images'][i]!=b['images'][i]])
    print('Diagnostic only. Per-draw readback changes GPU synchronization.')


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,2700)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'388 trace interrupted',0x30)
            raise
