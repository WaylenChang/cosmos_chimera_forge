"""Sample the same set of clothed poses in any candidate built from 156."""

import json
from cloth157 import room


def prepare(path):
    probe = (path / "mineHold.js").read_text()
    metrics = (path / "screen156.js").read_text()
    groups = [
        "idle_long",
        "walk",
        "run",
        "climb_move",
        "craft_forge",
        "atk_sling_whirl",
        "revive_ally",
        "interact_pickup",
        "jump_forward",
        "mine_pick",
    ]
    program = (
        probe[: probe.index(" const [id,c]")]
        + """
 const clips=[...asset.actualClips];
 const measure=(()=>{
 const a=new V(),b=new V(),inside=new V();
 """
        + metrics[
            metrics.index(" function inspect(q)") : metrics.index(" for(const [id,c]")
        ]
        + """
 return {inspect,bottomMetrics};
 })();
 for(const motion of """
        + json.dumps(groups)
        + """){
  const [id,c]=clips.find(([,c])=>c.name==='chr_'+motion);
  v.mixer.stopAllAction();v.clip=c;v.id=id;
  const action=v.mixer.clipAction(c).setLoop(THREE.LoopOnce,1);
  action.clampWhenFinished=true;action.reset().play();
  const t=c.duration*.5;
  for(let i=0;i<4;i++){
   const time=Math.min(c.duration,t+i/30);
   action.enabled=true;action.paused=false;v.mixer.setTime(clipTime(v,time));
   v.clone.updateMatrixWorld(true);window.fitFrame(v,time);v.clone.updateMatrixWorld(true);
  }
  const root=surface();
  const bottoms=v.meshes.filter(({mesh:m})=>m.visible&&m.userData.wardrobeSlot==='bottoms');
  const stats=panels.map(q=>measure.inspect(q));
  const hits=panels.map(q=>inspect(root,q));
  results.push({motion,stats,hits,bottoms:measure.bottomMetrics(bottoms)});
  pictures[motion]=[shot('world'),shot('sleeves'),shot('world',1.57),shot('world',3.14)];
 }
 return {summary:results.map(r=>[r.motion,Math.max(...r.stats.map(a=>a[1])),r.hits.flat().length]),pictures,results};
})()
"""
    )
    (path / "poses.js").write_text(program)
    code = (path / "verify.cjs").read_text()
    js = (
        code[: code.index(" const result=await ev(fs.readFileSync")]
        + """ const result=await ev(fs.readFileSync('poses.js','utf8'));
"""
        + code[code.index(" fs.writeFileSync(process.env.OUT+'/result.json'") :]
    )
    (path / "poses.cjs").write_text(js)


if __name__ == "__main__":
    prepare(room)
