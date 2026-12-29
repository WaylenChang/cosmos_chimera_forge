"""Reserve the existing room browser only after the previous benchmark exits."""
from perf_features import TWO_SLEEVES
import base64
import ctypes
from functools import partial
import io
import json
import os
import sys
import traceback
from PIL import Image
import psutil
from measure328 import read, report, run
from measure330 import supervise
from paired329 import paired
from perf332 import room, release
from pixels328 import compare


def wait_for_browser(predecessor='measure330.py',*,independent=False):
    pid=os.environ.get('AMEMORI_AFTER')
    if not pid:
        return
    try:
        task=psutil.Process(int(pid))
        release.require(any(s.endswith(predecessor) for s in task.cmdline()) and
                        '--worker' in task.cmdline(),'Unexpected predecessor')
        print('Waiting for',predecessor,pid)
        status=task.wait(timeout=1500)
        if independent and status not in (None,0):
            print('Unrelated benchmark exited with',status,'checking for outstanding Node work')
        else:
            release.require(status in (None,0),f'Previous benchmark exited with {status}')
    except psutil.NoSuchProcess:
        pass
    for p in psutil.process_iter(['ppid','name']):
        if p.info['ppid']==int(pid) and p.info['name']=='node.exe':
            raise RuntimeError('Previous worker left a Node child')


def native_pair(room=room):
    path=run(True,True,room,True,partial(paired,native=True))
    a,b=read(path,'base'),read(path,'result')
    release.require(all(j['jobs']==0 for j in a['jobs']),'Control ran strip kernel')
    release.require(all(j['jobs'] and not j['fallback'] for j in b['jobs']),'Strip fallback')
    keys=('panel','ring') if room.name in TWO_SLEEVES else ('fold','panel','ring')
    for key in keys:
        print(key,a[key],b[key])
        release.require(b[key]['jobs']>a[key]['jobs'] and not b[key]['fallback'],key)
    release.require(len(a['snapshots'])==24 and a['snapshots']==b['snapshots'],'Pose mismatch')
    if 'draw' in a or 'draw' in b:
        release.require(len(a['draw'])==len(b['draw'])==len(a['raw'])==len(b['raw'])==24,'Missing draw inputs')
        print('Same draw inputs',a['draw']==b['draw'],'pixel changes',
              [(i,x,y) for i,(x,y) in enumerate(zip(a['raw'],b['raw'])) if x!=y])
    diffs=[]
    for state,x,y in zip(a['snapshots'],a['images'],b['images'],strict=True):
        left,right=[Image.open(io.BytesIO(base64.b64decode(v.split(',')[1]))).convert('RGBA') for v in (x,y)]
        release.require(left.size==right.size and left.height>320 and left.getbbox(),'Invalid native capture')
        if left.tobytes()==right.tobytes():
            continue
        for j in range(left.height):
            for i in range(left.width):
                p,q=left.getpixel((i,j)),right.getpixel((i,j))
                if p!=q:
                    diffs.append([state['clip'],state['j'],i,j,*[v-u for u,v in zip(p,q)]])
    (path/'native-deltas.json').write_text(json.dumps(diffs))
    print('24 native pairs',left.size,'changed pixels',len(diffs))
    release.require(not diffs,'Native image mismatch')
    if 'draw' in a:
        release.require(a['draw']==b['draw'],'Native draw inputs changed')
        release.require(a['raw']==b['raw'],'Raw framebuffer probe changed')
    return a,b


def worker():
    wait_for_browser()
    release.verify(live=True)
    print('Starting native paired diagnostic')
    native_pair()
    print('Starting separate unmodified player replay')
    test=run(True,True,room,True)
    ref=release.DEST/'match1798160484936589300'
    compare(ref,test)
    trials=[]
    for i,candidate in enumerate((True,False,False,True),1):
        print('Live trial',i,'of 4',room.name if candidate else release.DEST.name)
        folder=run(candidate,False,room,True)
        result=read(folder,'result')
        if candidate:
            for key in ('strip','fold','panel','ring'):
                stats=result[key]
                print(key,stats)
                release.require(stats['jobs']>0 and stats['fallback']==0,key)
        trials.append(folder)
        report([folder])
    report(trials)
    print('Completed trials. Evaluate live gate separately.')


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Amemori 332 test interrupted',0x30)
            raise
