"""Paired, independent and live measurements for two concurrent sleeves."""
import ctypes
import sys
import traceback
from measure335 import worker,supervise
from perf338 import room


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker(room,2)
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Amemori 338 test interrupted',0x30)
            raise
