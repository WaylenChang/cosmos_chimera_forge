"""Run the isolated and mounted sleeve checks after the other browser jobs."""
import ctypes
import os
import subprocess
import sys
import time
import traceback
import urllib.request
from pathlib import Path

from measure330 import supervise
from measure332 import wait_for_browser
from measure342 import worker
from perf398 import room,port,here,release

logs=release.BASE/'checks398'


def run():
    wait_for_browser('measure397.py',independent=True)
    os.environ.pop('AMEMORI_AFTER',None)
    root=here.parent.parent
    for args in (['perf398.py'],['test335.py','13','--398'],['time342.py','--398']):
        print(time.ctime(),'Running',*args,flush=True)
        subprocess.run([sys.executable,'-B','-u',str(here/args[0]),*args[1:]],
                       check=True,cwd=root,creationflags=subprocess.CREATE_NO_WINDOW)
    print(time.ctime(),'Starting dedicated room',port,flush=True)
    with (logs/'server.log').open('a') as log:
        server=subprocess.Popen([sys.executable,'-B','-u',str(here/'perf398.py'),'--serve'],
             cwd=root,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        print('Temporary room PID',server.pid,flush=True)
        try:
            for attempt in range(45):
                if server.poll() is not None:
                    raise RuntimeError('Temporary server exited before test')
                try:
                    with urllib.request.urlopen(f'http://127.0.0.1:{port}/studio.js',timeout=3) as reply:
                        release.require(reply.read()==(room/'studio.js').read_bytes(),'Unexpected served player')
                    break
                except OSError:
                    time.sleep(1)
            else:
                raise RuntimeError('Temporary room unavailable')
            worker(room,'measure397.py')
        finally:
            if server.poll() is None:
                server.terminate()
                server.wait(timeout=15)
    print(time.ctime(),'Temporary room stopped')


if __name__=='__main__':
    if '--worker' in sys.argv:
        run()
    else:
        try:
            logs.mkdir(exist_ok=True)
            supervise(logs,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'398 sleeve checks interrupted',0x30)
            raise
