import os
import sys
import subprocess
from verify_fixed96 import BASE, read, check_inputs, require

D=BASE/'rain82perf100'


def run(name):
    src=(D/'verify.cjs').read_text()
    body="""
 const result=await ev(`(async()=>{
  const wait=()=>new Promise(resolve=>requestAnimationFrame(resolve));
  for(let i=0;i<10;i++)await wait();
  preview100.start(true);
  while(!preview100.result){
   if(preview100.failure)throw Error(preview100.failure);
   await wait();
  }
  return preview100.result;
 })()`);
 fs.writeFileSync(process.env.OUT+'/preview.json',JSON.stringify(result));
 console.log(result.fps,result.speed,result.steps,result.prepared,result.bytes,result.shots,result.draws);
 }
"""
    code=src[:src.index(' const result=await ev')]+body+src[src.index(' }finally{ws.close()'):]
    subprocess.run(['node','-','detail'],input=code.encode(),cwd=D,check=True,
                   env={**os.environ,'OUT':name,'BASE91':'0','DENSE':'1'})


def check(name):
    check_inputs(D/name)
    r=read(D/name,'preview')
    marks=r['marks']
    require(len(marks)==121 and r['steps']==120,'Wrong step count')
    require(marks[0]['steps']==marks[-1]['steps'],'Unexpected integration during playback')
    for i,m in enumerate(marks):
        require(abs(m['time']-r['initial']-i/30)<1e-8 and m['paints']==marks[0]['paints']+i,'Missed frame')
    require(r['shots']==[dict(i=i,equal=True) for i in (0,1,30,60,90,120)],'Replay pixel drift')
    require(r['draws']['triangles']==855490 and r['draws']['calls']==706,'Draw mismatch')
    dt=sorted(b['now']-a['now'] for a,b in zip(marks,marks[1:]))
    require(min(dt)>0 and abs(r['fps']-120000/sum(dt))<1e-7,'Rate mismatch')
    require(abs(r['speed']-4000/sum(dt))<1e-7,'Speed mismatch')
    print(name,'FPS',120000/sum(dt),'p95',dt[113],'max',dt[-1])


if __name__=='__main__':
    if '--run' in sys.argv:
        run(sys.argv[1])
    check(sys.argv[1])
