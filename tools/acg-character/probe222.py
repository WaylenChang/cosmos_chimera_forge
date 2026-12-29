"""Compare particle-only material laws under identical live supports before the full surface pass."""
from cloth217 import ROOT,room,wasm97,publish,digest
from hold220 import material
from probe214 import change
from tempfile import TemporaryDirectory
from pathlib import Path
import os,sys,subprocess,json,time,socket
import numpy as np

variants=[
 (1,1,1,1),(.1,.2,1,1),(.1,.2,0,1),(.1,.2,.5,.2),
 (.01,.01,0,1),(.01,.01,1,1),(.1,.05,1,.05),(1,1,1,.1),
]


def instrument(code):
    code=material(code)
    code=change(code,'function sleeveMaterial(silk,panels,view){',"""function sleeveMaterial(silk,panels,view){
 const options="""+json.dumps(variants)+""";
 const trials=options.map((option,k)=>trial214(silk,panels,view,option,k));
 return dt=>{for(const run of trials)run(dt)};
}
function trial214(silk,panels,view,option,k214){""")
    code=change(code,'links.push({a,b,len,gain:amount/(a.pin||b.pin?1:2)});',"""const compression=c===k?1:option[0];
   const stiffness=r!==j&&c!==k?option[1]:1;
   links.push({a,b,len,compression,gain:stiffness*amount/(a.pin||b.pin?1:2)});""")
    code=change(code,'   widthAxis.normalize();','   widthAxis.normalize().lerp(targetSpan.copy(d).normalize(),1-option[2]).normalize();')
    code=change(code,'hinge220(a,b,d,gain,false);','hinge220(a,b,d,gain*option[3],false);')
    return change(code,'  seed215=valid215&&!reset&&dt>0;',"""  if(window.record214)window.record214.push({side,k:k214,reset,
    points:sheets.map(s=>s.map(row=>row[C].x.toArray()))});
  return;
  seed215=valid215&&!reset&&dt>0;""")


def stage(tmp):
    if digest(room/'studio.js')!='d4810ea1bb3c97b6c2c3b541daf4251457a3ad1c6828d08a0093e86bad4c54a0':
        raise ValueError('217 player drift')
    publish(room,tmp,instrument((room/'studio.js').read_text(encoding='utf8')),19018,19020)
    runner=(room/'surface.cjs').read_text().replace('19018/','19020/').replace("'mineHold.js'","'probe214.js'")
    (tmp/'trial.cjs').write_text(runner)
    probe=(room/'mineHold.js').read_text()
    probe=probe[:probe.index('  const points=panels.map(q=>probe(q));')]
    probe=change(probe,'  const t=Math.min(j,18)*c.duration/n;','  window.record214=[];const t=Math.min(j,18)*c.duration/n;')
    probe+='  results.push(window.record214);\n }\n return {summary:n,results};\n})()'
    (tmp/'probe214.js').write_text(probe)


def run():
    with TemporaryDirectory(dir=ROOT,prefix='probe222-') as folder:
        tmp=Path(folder)
        stage(tmp)
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),str(tmp)],stderr=subprocess.DEVNULL)
        try:
            for _ in range(80):
                if proc.poll()!=None:raise RuntimeError('Server exited')
                try:
                    with socket.create_connection(('127.0.0.1',19020),.2):break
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
                    rows.append(dict(y=tip[-1,1],angle=angle,drop=drop[-1],minimum=drop[18:].min(),rise=rise.max(),end=travel[-5:].max(),path=travel[18:].sum()))
                result.append(dict(option=option,rows=rows))
                print(k,[np.round(list(r.values()),1).tolist() for r in rows])
            (room/'particle222.json').write_text(json.dumps(result,indent=2))
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__=='__main__':
    if len(sys.argv)==2:
        wasm97.DST=Path(sys.argv[1])
        wasm97.serve()
    else:
        run()
