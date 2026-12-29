"""Separate world-space resets and sleeve motion in the upper-arm frame."""
from cloth215 import room,digest
import os,subprocess,json

def run():
    probe=(room/'surface.js').read_text()
    probe=probe[:probe.index(' for(const [id,c] of clips.filter')]+r"""
 const [id,c]=clips.find(([,c])=>c.name==='chr_roll_dodge_backward');
 v.mixer.stopAllAction();v.clip=c;v.id=id;
 const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
 action.clampWhenFinished=true;action.reset().play();
 const rows=[];
 let prev;
 for(let j=0;j<=Math.round(c.duration*30);j++){
  const t=Math.min(j/30,c.duration),effective=clipTime(v,t);
  action.enabled=true;action.paused=false;v.mixer.setTime(effective);
  v.clone.updateMatrixWorld(true);window.fitFrame(v,t);v.clone.updateMatrixWorld(true);
  const pelvis=body.skeleton.bones.find(b=>b.name==='Hips');
  const hip=new V().setFromMatrixPosition(pelvis.matrixWorld);
  const worlds=panels.map(q=>{
   const m=q.mesh,p=m.geometry.attributes.position;
   const bone=body.skeleton.bones.find(b=>b.name===q.key+'UpperArm');
   const inverse=bone.matrixWorld.clone().invert();
   const points=Array.from({length:4674},(_,i)=>m.boneTransform(i,new V().fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld));
   return {points,arm:points.map(x=>x.clone().applyMatrix4(inverse)),origin:new V().setFromMatrixPosition(bone.matrixWorld)};
  });
  const travel=worlds.map((s,f)=>{
   if(!prev)return null;
   const a=prev.worlds[f],b=s;
   const peak=k=>Math.max(...b[k].map((v,i)=>v.distanceTo(a[k][i])))*1000;
   return {side:panels[f].key,global:peak('points'),relative:peak('arm'),support:1000*s.origin.distanceTo(a.origin)};
  });
  rows.push({j,t,effective,hip:hip.toArray(),hipMM:prev?1000*hip.distanceTo(prev.hip):0,travel});
  prev={hip,worlds};
 }
 return {summary:rows.length,duration:c.duration,beforeEnd:clipTime(v,c.duration-1e-6),rows};
})([0,0,true])
"""
    (room/'relative216.js').write_text(probe)
    (room/'relative216.cjs').write_text((room/'surface.cjs').read_text().replace("'surface.js'","'relative216.js'"))
    folder=room/'relative216'
    subprocess.run(['node',room/'relative216.cjs','detail'],check=True,env={**os.environ,'OUT':folder.name,'FAST':'1'})
    data=json.loads((folder/'result.json').read_bytes())
    if data['summary']!=20:raise ValueError('Unexpected roll length')
    print(data['beforeEnd'],data['rows'][-1])

if __name__=='__main__':
    run()
