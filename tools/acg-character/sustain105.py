"""Measure continuous wall-clock throughput on a single dedicated Chrome tab."""
from verify_fixed96 import BASE, check_inputs, read, require
import math
import os
import sys
import subprocess
from statistics import median


def run(version,name):
    folder=BASE/f'rain82perf{version}'
    src=(folder/'verify.cjs').read_text()
    probe="""
(async()=>{
 const wait=()=>new Promise(resolve=>requestAnimationFrame(()=>resolve(performance.now())));
 const engine=playback96;
 if(window.preview100||Number($('playRate')?.value||1)!==1||!engine)throw Error('Expected 1x live room');
 const metrics=()=>({...engine.stats,t:clock,debt:engine.debt,...window.phases105,
   ...window.batch98?.stats,...window.chest102?.stats,...window.body103?.stats});
 const v=views[0],clip=v.clip;
 const init=engine.stats.steps;
 while(engine.stats.steps-init<90)await wait();
 const marks=[];
 let last=0;
 for(;;){
  const now=await wait();
  if(document.hidden||views[0]!==v||clip!==v.clip||window.freeze||Number($('playRate')?.value||1)!==1)
   throw Error('Transport interrupted');
  if(last===engine.stats.paints)continue;
  last=engine.stats.paints;
  marks.push({now,...metrics()});
  if(now-marks[0].now>=20000)break;
 }
 return {marks,view:[innerWidth,innerHeight,devicePixelRatio],camera:v.camera.position.toArray(),
         draws:{...renderer.info.render},clip:clip.name};
})()
"""
    body="""
 const result=await ev(process.env.MEASURE101);
 fs.writeFileSync(process.env.OUT+'/timing.json',JSON.stringify(result));
 }
"""
    code=src[:src.index(' const result=await ev')]+body+src[src.index(' }finally{ws.close()'):]
    subprocess.run(['node','-','detail'],cwd=folder,input=code.encode(),check=True,
                   env={**os.environ,'DENSE':'1','BASE91':'0','OUT':name,'MEASURE101':probe})


def score(version,marks):
    '''Compute the live gate from actual counters, independent of any summaries.'''
    require(len(marks)>1,'Empty live interval')
    a,b=marks[0],marks[-1]
    dt=(b['now']-a['now'])/1000
    require(dt>=20 and math.isfinite(dt),'Short or invalid measurement')
    distinct=0
    for x,y in zip(marks,marks[1:]):
        require(all(math.isfinite(m[k]) for m in (x,y)
                    for k in ('now','steps','t','debt','paints','initial')),'Invalid mark')
        require(y['now']>x['now'] and y['paints']==x['paints']+1,'Lost paint or stalled clock')
        steps=y['steps']-x['steps']
        require(steps>=0 and steps==int(steps) and x['initial']==y['initial'],'Reset during playback')
        require(abs((y['t']-x['t'])*30-steps)<1e-6,'Timeline disagrees with fixed steps')
        distinct+=int(steps>0)
    fps=(b['paints']-a['paints'])/dt
    hz=(b['steps']-a['steps'])/dt
    debt=b['debt']-a['debt']
    if int(version)!=99:
        for key in ('parallel','matrixBatches','tension','fields','body'):
            require(b[key]>a[key],key+' inactive')
    passed=distinct/dt>=30 and hz>=30 and abs(hz/30-1)<.003 and debt<=.001
    return dict(fps=fps,hz=hz,speed=hz/30,debt=debt,passed=passed)


def report(version,name):
    folder=BASE/f'rain82perf{version}'/name
    inputs=check_inputs(folder)
    result=read(folder,'timing')
    require(result['view']==[1160,820,1] and result['clip']=='chr_climb_move','View drift')
    require(result['draws']['calls']==706 and result['draws']['triangles']==855490,'Render load drift')
    marks=result['marks']
    a,b=marks[0],marks[-1]
    seconds=(b['now']-a['now'])/1000
    steps=b['steps']-a['steps']
    require(seconds>=20 and steps>0 and b['initial']==a['initial'],'Interrupted measurement')
    require(abs((b['t']-a['t'])*30-steps)<1e-6,'Skipped timeline')
    intervals=sorted(y['now']-x['now'] for x,y in zip(marks,marks[1:]))
    require(min(intervals)>0 and b['paints']-a['paints']==len(intervals),'Missed paint')
    print(version,name,len(intervals),'paints',steps,'steps',
          '%.3f FPS, %.3f Hz, %.4fx, debt %.3f -> %.3f, median %.1f p95 %.1f max %.1f ms' %
          (len(intervals)/seconds,steps/seconds,steps/30/seconds,a['debt'],b['debt'],
           median(intervals),intervals[int(.95*len(intervals))],max(intervals)))
    for key in ('pose','drape','sleeves','upload','skirt','attachments','profiles','join','rays','contacts','post','render'):
        if key in b:print(key,round((b[key]-a[key])/steps,2),end=' ')
    print()
    return inputs


if __name__=='__main__':
    reference=None
    for version in sys.argv[2:]:
        if os.environ.get('RUN_LIVE')=='1':
            run(version,sys.argv[1])
        mount=report(version,sys.argv[1])
        require(reference is None or mount==reference,'Mount mismatch')
        reference=mount
