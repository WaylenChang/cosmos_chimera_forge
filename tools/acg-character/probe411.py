"""Run a deterministic, mounted GPU diagnostic or an unprofiled 1x interval."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path

import psutil
from stage411 import HERE, ROOM, check, release


def available():
    record=release.BASE/'guard407.log'
    if not record.exists():
        return
    job=Path(record.read_text(encoding='utf8').splitlines()[0])
    pids=json.loads((job/'pids.json').read_bytes())
    for p in psutil.process_iter(['pid','ppid','name','cmdline']):
        if p.info['ppid']==pids['worker'] and p.info['name']=='node.exe':
            raise RuntimeError('407 still owns the browser')
        if p.pid==pids['worker'] and any('perf407.py' in s for s in (p.info['cmdline'] or [])):
            raise RuntimeError('407 worker still running')


def run(mode,expression=None,live=False):
    available()
    src=(ROOM/'verify.cjs').read_text()
    prefix=src[:src.index(' const result=await ev')]
    prefix=prefix.replace('&gait=climb_move',f'&study={mode}&gait=climb_move')
    if live:
        probe=(HERE/'sustain105.py').read_text().split('probe="""')[1].split('"""')[0]
        probe=probe.replace('const metrics=()=>({','const metrics=()=>({gpu:{...window.study411.stats},')
    else:
        prefix=prefix.replace('await send("Page.navigate"',"""await send("Page.enable");
 await send('Page.addScriptToEvaluateOnNewDocument',{source:'window.freeze=true'});
 await send("Page.navigate" """)
        probe=expression or """(()=>{
 const fixed=playback96;
 cancelAnimationFrame(frame);fixed.stop();window.freeze=false;
 for(let i=0;i<3;i++){fixed.pump(1000+i*1000/30);fixed.render()}
 return {gpu:{...window.study411?.stats},ticks:fixed.stats,clock,
         clip:views[0].clip.name,draws:{...renderer.info.render}};
})()"""
    name=('live' if live else 'smoke')+str(mode)+'_'+str(time.time_ns())
    code=prefix+' const result=await ev('+json.dumps(probe)+''');
 if(failure)throw failure;
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 }
'''+src[src.index(' }finally{ws.close()'):]
    subprocess.run(['node','-','detail'],cwd=ROOM,input=code.encode(),check=True,
                   env={**os.environ,'DENSE':'1','OUT':name,'ROOM_CDP_PORT':'19383','BASE155':'0'})
    folder=ROOM/name
    print(mode,name,flush=True)
    return folder,json.loads((folder/'result.json').read_bytes())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',type=int)
    args=parser.parse_args()
    check()
    print(run(args.mode)[1])
