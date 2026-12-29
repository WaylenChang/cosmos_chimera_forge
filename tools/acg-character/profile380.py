"""Sample the independent 380 control after queued player checks."""
import ctypes
import sys
import traceback
from measure330 import supervise
from perf380 import room
from profile358 import worker


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker(room,'measure384.py',True)
    else:
        try:
            supervise(room,__file__,2700)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'380 profile interrupted',0x30)
            raise
