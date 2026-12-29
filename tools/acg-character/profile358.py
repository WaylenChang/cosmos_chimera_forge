"""Inspect real browser workers and the main thread during dressed climbing."""
import ctypes
import json
import sys
import traceback
from measure328 import run,read
from measure330 import supervise
from measure332 import wait_for_browser
from perf356 import room,release
from profile340 import analyze


def sample(code,probe,out):
    probe=probe.replace('init<90','init<2').replace('>=20000','>=15000')
    start=code.index(' const result=await ev')
    prefix=code[:start].replace('const ops=new Map();','const sessions=new Set(),ops=new Map();')
    prefix=prefix.replace('if(v.id)ops.get',"""
    if(v.method==='Target.attachedToTarget'&&v.params.targetInfo.type==='worker')sessions.add(v.params.sessionId);
    if(v.method==='Target.detachedFromTarget')sessions.delete(v.params.sessionId);
    if(v.id)ops.get""")
    prefix=prefix.replace('const send=(method,params={})','const send=(method,params={},sessionId)').replace(
        '{id:key,method,params}', '{id:key,method,params,sessionId}')
    release.require('params,sessionId}' in prefix and 'sessions.add' in prefix,'CDP session hook')
    return prefix+"""
 await ev(`(async()=>{
  const start=playback96.stats.steps;
  while(playback96.stats.steps-start<40)await new Promise(r=>requestAnimationFrame(r));
  return true;
 })()`);
 await send('Target.setAutoAttach',{autoAttach:true,flatten:true,waitForDebuggerOnStart:false});
 const targets=[undefined,...sessions];
 console.log('Profiling main and',targets.length-1,'workers');
 if(targets.length<3)throw Error('Missing live worker sessions');
 await Promise.all(targets.map(async session=>{
  await send('Profiler.enable',{},session);
  await send('Profiler.setSamplingInterval',{interval:1500},session);
  await send('Profiler.start',{},session);
 }));
 const result=await ev("""+json.dumps(probe)+""");
 await Promise.all(targets.map(async(session,i)=>{
  const {profile}=await send('Profiler.stop',{},session);
  const folder=process.env.OUT+'/lane'+i;
  fs.mkdirSync(folder);
  fs.writeFileSync(folder+'/cpu.json',JSON.stringify(profile));
 }));
 fs.writeFileSync(process.env.OUT+'/result.json',JSON.stringify(result));
 console.log(process.env.OUT,result.clip,result.draws,result.marks.length);
 }
"""+code[code.index(' }finally{ws.close()'):]


def worker(room=room, predecessor='measure358.py', independent=False):
    wait_for_browser(predecessor,independent=independent)
    release.verify(live=True)
    out=run(True,False,room,True,sample)
    active=0
    for folder in sorted(out.glob('lane*')):
        cpu=read(folder,'cpu')
        names={n['callFrame']['functionName'] for n in cpu['nodes']}
        sleeve='prefix336' in names or 'support172' in names
        active+=int(sleeve)
        print(folder.name,'sleeve',sleeve,'samples',len(cpu['samples']))
        analyze(folder)
    release.require(active==2,'Expected both active sleeve profiles')


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Browser profile interrupted',0x30)
            raise
