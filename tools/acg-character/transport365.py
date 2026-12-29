"""Compare controlled playback transitions with the independently mounted release."""
import ctypes
import json
import sys
import traceback
from measure328 import run,read
from measure330 import supervise
from measure332 import wait_for_browser
from perf365 import room,here,release


def transport(code,probe,out):
    probe=probe[:probe.index(' for(const [name,n] of plan)')]+(here/'transport365.js').read_text()
    return code[:code.index(' const result=await ev')]+"""
 const result=await ev("""+json.dumps(probe)+""");
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 console.log(process.env.OUT,result.trace.map(t=>t.label),result.worker);
 }
"""+code[code.index(' }finally{ws.close()'):]


def worker(room=room,predecessor='measure367.py',independent=True):
    wait_for_browser(predecessor,independent=independent)
    release.verify(live=True)
    a,b=[run(candidate,True,room,False,transport) for candidate in (False,True)]
    release.require(read(a,'mount')==read(b,'mount'),'Mount drift')
    base,test=[read(folder,'result') for folder in (a,b)]
    for key in ('trace','snapshots'):
        release.require(len(test[key])==18 and base[key]==test[key],key+' drift')
    stats=test['worker']
    release.require(stats['packed365']>=2 and stats['completed']==stats['launched']
                    and not stats['fallback'] and not stats['stalled'],'Worker fallback')
    print('Matched transport and visible states',len(test['trace']))


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Transport 365 interrupted',0x30)
            raise
