"""Verify transport before the contiguous four-run benchmark."""
import ctypes
import sys
import traceback
from measure330 import supervise
from perf392 import room
from transport365 import worker as transport
from compare357 import worker as compare
import os


if __name__=='__main__':
    if '--worker' in sys.argv:
        transport(room,'measure394.py',True)
        os.environ.pop('AMEMORI_AFTER',None)
        compare(room,'measure392.py')
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'392 comparison interrupted',0x30)
            raise
