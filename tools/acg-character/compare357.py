"""Run a contiguous candidate/Release/Release/candidate sequence."""
import ctypes
import sys
import traceback
from audit332 import audit
from measure328 import run,report,read
from measure330 import supervise
from measure332 import wait_for_browser
from measure342 import validate_live
from perf357 import release,room


def worker(room,predecessor):
    wait_for_browser(predecessor)
    release.verify(live=True)
    first=[]
    for i,candidate in enumerate((True,False,False,True),1):
        print('Starting',i,'of 4',room.name if candidate else release.DEST.name)
        first.append(run(candidate,False,room,candidate))
        report(first[-1:])
    print('Sustained playback gate',audit(first))


def main(room,script,predecessor):
    if '--worker' in sys.argv:
        worker(room,predecessor)
    else:
        try:
            supervise(room,script,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),room.name+' comparison interrupted',0x30)
            raise


if __name__=='__main__':
    main(room,__file__,'measure357.py')
