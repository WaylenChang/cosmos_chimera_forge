"""Watch an existing benchmark and validate the independent receipts at exit."""
from pathlib import Path
import ctypes
import sys
import time
import traceback
from measure328 import release, room, report

def receipts(start):
    return sorted((p for root in (room,release.DEST) for pattern in ('live*','match*')
                   for p in root.glob(pattern) if p.is_dir() and p.name.lstrip('livematch').isdigit()
                   and int(p.name.lstrip('livematch'))>=start),key=lambda p:p.name.lstrip('livematch'))

def watch(pid,start):
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.OpenProcess.restype=ctypes.c_void_p
    handle=kernel.OpenProcess(0x100000,False,pid)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    limit=time.monotonic()+900
    while True:
        runs=receipts(start)
        completed=[p for p in runs if (p/'result.json').exists()]
        print(time.strftime('%H:%M:%S'),len(completed),'/ 6 complete',runs[-1].name,flush=True)
        state=kernel.WaitForSingleObject(ctypes.c_void_p(handle),15000)
        if state==0:
            break
        if state!=258 or time.monotonic()>limit:
            raise RuntimeError('Check worker and child processes before restarting')
    runs=receipts(start)
    completed=[p for p in runs if (p/'result.json').exists()]
    report(completed)
    release.require(len(completed)==6,'Benchmark interrupted or incomplete')
    print('Measurement completed. Real-time gate remains separate.')

if __name__=='__main__':
    try:
        watch(int(sys.argv[1]),int(sys.argv[2]))
    except Exception:
        traceback.print_exc(file=sys.stdout)
        sys.stdout.flush()
        ctypes.windll.user32.MessageBoxW(None,'Measurement failed or stopped. See perf328/status.log.','Amemori 328',0x30)
        raise
