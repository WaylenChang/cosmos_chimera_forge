"""Compare particle-only material laws under identical live supports before the full surface pass."""
from cloth213 import ROOT,room,wasm97,publish,digest
from cloth217 import room as output
from tempfile import TemporaryDirectory
from pathlib import Path
import os,sys,subprocess,json,time,socket
import numpy as np

variants=[(c,d,s,b,w,180,6) for c,d,s,b,w in [
 (1,1,1,1,1),(1,1,1,1,0),(.1,.1,1,1,0),(.1,.1,.2,1,0),
 (1,1,.2,1,0),(.1,.1,.2,.2,0),(.1,.1,1,1,1),(1,1,.2,1,1)]]
def change(code,a,b):
    if code.count(a)!=1:raise ValueError(a)
    return code.replace(a,b)


def viscous(code,rate,drag):
    code=change(code,'steps,h,reset,drag,air,support,constrain}){','steps,h,reset,drag,air,support,constrain,dissipate,viscous=1.5}){')
    code=change(code,'h*(1.5+drag*relative.length())','h*(viscous+drag*relative.length())')
    code=change(code,'for(const q of free)q.v.subVectors(q.x,q.last).multiplyScalar(1/h);',
                'for(const q of free)q.v.subVectors(q.x,q.last).multiplyScalar(1/h);\n  if(dissipate)dissipate(h);')
    code=change(code,' function bend152(){',Path(__file__).with_name('damp214.js').read_text()+' function bend152(){')
    marker='  solveFabric({steps,h,reset,fixed,free:particles164,links,drag,'
    code=change(code,marker,'  if(steps)for(const q of fixed)q.v.subVectors(q.end,q.start).multiplyScalar(1/(steps*h));\n'+marker+'\n   dissipate:tick=>damp214(tick,'+rate+'),viscous:'+drag+',')
    return code


def instrument(code):
    if len(variants[0])==7:
        code=viscous(code,'option[5]','option[6]')
    code=change(code,'function sleeveMaterial(silk,panels,view){',"""function sleeveMaterial(silk,panels,view){
 const options="""+json.dumps(variants)+""";
 const trials=options.map((option,k)=>trial214(silk,panels,view,option,k));
 return dt=>{for(const run of trials)run(dt)};
}
function trial214(silk,panels,view,option,k214){""")
    code=change(code,'links.push({a,b,len,gain:amount/(a.pin||b.pin?1:2)});',"""const compression=r===j?option[0]:c!==k?option[1]:1;
   const stiffness=r!==j&&c!==k?option[2]:1;
   links.push({a,b,len,compression,gain:stiffness*amount/(a.pin||b.pin?1:2)});""")
    code=change(code,'delta152.lerpVectors(a.x,d.x,t).sub(b.x).multiplyScalar(gain);',
        'delta152.lerpVectors(a.x,d.x,t).sub(b.x).multiplyScalar(gain*option[3]);')
    code=change(code,'multiplyScalar(.057*gain);','multiplyScalar(.057*gain*option[4]);')
    code=change(code,'  ready=true;\n  routed162=false;surface154();',"""  ready=true;
  if(window.record214)window.record214.push({side,k:k214,reset,
    points:sheets.map(s=>s.map(row=>row[C].x.toArray())),
    speeds:sheets.map(s=>s.map(row=>row[C].v.length()))});
  return;
  routed162=false;surface154();""")
    return change(code,'   widthAxis.normalize();','''   if(!option[4])widthAxis.copy(d);
   widthAxis.normalize();''').replace('.057*gain*option[4]', '.057*gain')


def stage(tmp):
    if digest(room/'studio.js')!='325646e05a35f769c393607bda0066855ad99a80030770a6305a3140bada32a5':
        raise ValueError('213 player drift')
    publish(room,tmp,instrument((room/'studio.js').read_text(encoding='utf8')),19014,19019)
    runner=(room/'surface.cjs').read_text().replace('19014/','19019/').replace("'mineHold.js'","'probe214.js'")
    (tmp/'trial.cjs').write_text(runner)
    probe=(room/'mineHold.js').read_text()
    probe=probe[:probe.index('  const points=panels.map(q=>probe(q));')]
    probe=change(probe,'  const t=Math.min(j,18)*c.duration/n;','  window.record214=[];const t=Math.min(j,18)*c.duration/n;')
    probe+='  results.push(window.record214);\n }\n return {summary:n,results};\n})()'
    (tmp/'probe214.js').write_text(probe)


def run():
    with TemporaryDirectory(dir=ROOT,prefix='probe214-') as folder:
        tmp=Path(folder)
        stage(tmp)
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),str(tmp)],stderr=subprocess.DEVNULL)
        try:
            for _ in range(80):
                if proc.poll()!=None:raise RuntimeError('Server exited')
                try:
                    with socket.create_connection(('127.0.0.1',19019),.2):break
                except OSError:time.sleep(.1)
            subprocess.run(['node',tmp/'trial.cjs','detail'],env={**os.environ,'OUT':'trial214'},check=True,timeout=340)
            data=json.loads((tmp/'trial214/result.json').read_bytes())['results']
            if len(data)!=61 or any(len(step)!=2*len(variants) for step in data):
                raise ValueError('Incomplete trial')
            result=[]
            for k,option in enumerate(variants):
                rows=[]
                for side in ['Right','Left']:
                    p=np.array([sample['points'] for step in data for sample in step if sample['side']==side and sample['k']==k])*1000
                    tip=p[:,0,-1]
                    travel=np.linalg.norm(np.diff(tip,axis=0),axis=1)
                    rise=np.maximum(0,np.diff(p[18:,:,:,1],axis=2)).sum(axis=2)
                    drop=p[:,0,0,1]-tip[:,1]
                    edge=tip[-1]-p[-1,0,-5]
                    angle=np.degrees(np.arctan2(np.hypot(edge[0],edge[2]),-edge[1]))
                    rows.append(dict(angle=angle,drop=drop[-1],minimum=drop[18:].min(),rise=rise.max(),end=travel[-5:].max(),path=travel[18:].sum()))
                result.append(dict(option=option,rows=rows))
                print(k,[np.round(list(r.values()),1).tolist() for r in rows])
            (output/'particle218.json').write_text(json.dumps(result,indent=2))
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__=='__main__':
    if len(sys.argv)==2:
        wasm97.DST=Path(sys.argv[1])
        wasm97.serve()
    else:
        run()
