"""Exercise the actual worker in a separate thread on captured arm geometry."""
import subprocess
import sys
from replay333 import solver
from perf335 import here, room, release


def program():
    src=(room/'studio.js').read_text(encoding='utf8')
    js=(here/'test335.cjs').read_text()
    control=solver(release.DEST).replace('return {draw154,dirs172};',
        'return {draw154,dirs172,support242,valid:eligible242&&!resolve196(true)&&evaluate185().residual<=.000081};')
    js=js.replace('CONTROL335',control)
    js=js.replace('// BUFFER335',src[src.index('function buffers335('):src.index('const pool338=') if 'const pool338=' in src else src.index('function sleeveMaterial(')])
    if room.name=='perf369':
        start=js.index("  const url=URL.createObjectURL",js.index(" function start369(){"))
        end=js.index("\n }",start)
        js=js[:start]+"""  return new (require('node:worker_threads').Worker)(
   'globalThis.self=globalThis;const {parentPort}=require("node:worker_threads");'+source+
   'parentPort.on("message",data=>self.onmessage({data}));',{eval:true});"""+js[end:]
        js=js.replace('  assert(data.flag[2]',"""  if(i>=3)assert(data.pose[26]>0&&data.pose[27]===0);
  assert(data.flag[2]""")
    if room.name in ('perf383','perf389','perf390','perf395','perf398','perf392','perf402','perf403','perf405'):
        helper=src[src.index('function panelWorker339('):src.index('const finishPool339=')]
        js=js.replace('const lanes={};',helper+'const lanes={};')
        js=js.replace('  const lane=lanes[side],',"""  if(!lanes[side].helper){
   const helper=new Worker('const self=globalThis;('+panelWorker339.toString()+')();require("node:worker_threads").parentPort.on("message",data=>self.onmessage({data}));',{eval:true});
   const {port1,port2}=new (require('node:worker_threads').MessageChannel)();
   helper.postMessage({port383:port1},[port1]);
   lanes[side].worker.postMessage({port383:port2},[port2]);
   lanes[side].helper=helper;
  }
  const lane=lanes[side],""")
        js=js.replace('lane.worker.terminate();','{lane.worker.terminate();lane.helper.terminate()}')
        js=js.replace('  assert(data.flag[2]',"""  if(i>=3)assert(data.pose[26]>0&&data.pose[27]===0);
  assert(data.flag[2]""")
    return js


if __name__=='__main__':
    if '--337' in sys.argv:
        from perf337 import room
    if '--342' in sys.argv:
        from perf342 import room
    if '--343' in sys.argv:
        from perf343 import room
    if '--344' in sys.argv:
        from perf344 import room
    if '--345' in sys.argv:
        from perf345 import room
    if '--359' in sys.argv:
        from perf359 import room
    if '--361' in sys.argv:
        from perf361 import room
    if '--369' in sys.argv:
        from perf369 import room
    if '--405' in sys.argv:
        from perf405 import room
    if '--403' in sys.argv:
        from perf403 import room
    if '--402' in sys.argv:
        from perf402 import room
    if '--398' in sys.argv:
        from perf398 import room
    if '--392' in sys.argv:
        from perf392 import room
    if '--395' in sys.argv:
        from perf395 import room
    if '--390' in sys.argv:
        from perf390 import room
    if '--389' in sys.argv:
        from perf389 import room
    if '--383' in sys.argv:
        from perf383 import room
    if '--379' in sys.argv:
        from perf379 import room
    if '--378' in sys.argv:
        from perf378 import room
    if '--376' in sys.argv:
        from perf376 import room
    if '--365' in sys.argv:
        from perf365 import room
    subprocess.run(['node','-',release.BASE/'rain82cloth293/bowShots/result.json',room/'strip329.wasm',
                    sys.argv[1] if len(sys.argv)>1 else '13'],input=program().encode(),
                   check=True,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
