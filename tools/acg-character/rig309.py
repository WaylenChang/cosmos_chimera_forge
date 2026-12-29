"""Measure input rig motion on the playback clock, before the room and cloth corrections."""
from wrap309 import room,roster,inputs
from tempfile import TemporaryDirectory
from pathlib import Path
import os,json,subprocess

def measure():
    runner=(room/'coverage.cjs').read_text()
    runner=runner[:runner.index(' const probe=')]+"""
 const data=await ev(fs.readFileSync('rig.js','utf8'));
 fs.writeFileSync(process.env.OUT+'/rig.json',JSON.stringify(data));
"""+runner[runner.index(' }\n }finally{ws.close()'):]
    runner=runner.replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    src=(room/'studio.js').read_text(encoding='utf8')
    start=src.index('function clock96(){')
    clock=src[start:src.index('(()=>{',start)]
    probe='(()=>{'+clock+"""
 window.freeze=true;
 const v=views[0],V=THREE.Vector3;
 const order=['Hips','LeftUpperArm','LeftLowerArm','LeftHand','RightUpperArm','RightLowerArm','RightHand'];
 const bones=order.map(name=>v.bones.get(name));
 if(!bones.every(Boolean))throw Error('Incomplete input bones');
 const data=[];
 for(const [id,c] of asset.actualClips){
  v.mixer.stopAllAction();v.id=id;v.clip=c;
  const act=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  act.clampWhenFinished=true;act.reset().play();
  const sim=clock96(),edge=Math.ceil(c.duration*30);
  const rows=[],roots=[];
  for(let k=0;k<=edge+2;k++){
   if(k){sim.add(1/30);sim.next()}
   const t=sim.time,phase=clipTime(v,t);
   act.enabled=true;act.paused=false;v.mixer.setTime(phase);
   v.clone.updateMatrixWorld(true);
   roots.push(v.root?.getWorldPosition(new V())??null);
   rows.push(bones.map(b=>b.getWorldPosition(new V())));
  }
  const steps=rows.slice(1).map((pts,j)=>pts.map((p,i)=>1000*p.distanceTo(rows[j][i])));
  const peak=order.map((_,i)=>Math.max(...steps.slice(0,edge-1).map(s=>s[i])));
  const delta=rows[edge].map((p,i)=>p.clone().sub(rows[edge-1][i]).multiplyScalar(1000));
  const root=roots[edge]?.clone().sub(roots[edge-1]).multiplyScalar(1000);
  const rel=delta.map(d=>d.clone().sub(delta[0]).length());
  const span=roots[edge-1]?.clone().sub(roots[0]).multiplyScalar(1000);
  const track=c.tracks.find(x=>x.name===v.root.name+'.position');
  const cycle=track?new V().fromArray(track.values,0).sub(new V().fromArray(track.values,track.values.length-3)).applyMatrix3(new THREE.Matrix3().setFromMatrix4(v.root.parent.matrixWorld)).multiplyScalar(1000):null;
  data.push({cycle:cycle?.toArray(),root:v.root?.name,shift:root?.toArray(),span:span?.toArray(),hip:delta[0].toArray(),rel,name:c.name,duration:c.duration,edge,peak,around:steps.slice(edge-3)});
 }
 return {order,data};
})()"""
    with TemporaryDirectory(dir=room) as tmp:
        d=Path(tmp)
        (d/'rig.js').write_text(probe)
        (d/'run.cjs').write_text(runner)
        subprocess.run(['node',d/'run.cjs','detail'],env={**os.environ,'OUT':'check'},check=True,timeout=360)
        for k,x in inputs().items():assert json.loads((d/'check'/k).read_bytes())==x
        result=json.loads((d/'check/rig.json').read_bytes())
        assert [(c['name'],c['duration']) for c in result['data']]==[(n,d) for n,d,_ in roster()]
        assert all(len(c['around'])==5 and all(len(s)==7 for s in c['around']) for c in result['data'])
        (room/'wrap309/rig.json').write_text(json.dumps(result,allow_nan=False))
        print(len(result['data']),result['order'])
        for c in result['data']:
            if c['name'] in ('chr_run','chr_walk','chr_mine_pick','chr_swim_move','chr_atk_axe_hammer_2h_front'):
                print(c['name'],c['edge'],[round(x,1) for x in c['around'][2]],'prior peaks',[round(x,1) for x in c['peak']])
if __name__=='__main__':measure()
