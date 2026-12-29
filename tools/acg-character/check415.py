"""Check fixed pose identity separately from live timings and cloth diagnostics."""
import collections
import json
import sys
import view415
from measure328 import read,run
from stage415 import ROOM,stage414,check

def compare(folder):
    reference=stage414.ROOM/'match1798201614625418700'
    assert read(reference,'mount')==read(folder,'mount')
    a,b=[read(p,'result')['snapshots'] for p in (reference,folder)]
    changes=collections.Counter()
    assert len(a)==len(b)==25
    for x,y in zip(a,b):
        assert all(x[k]==y[k] for k in ('clip','j','clock','phase','bones'))
        for before,after in zip(x['geometry'],y['geometry'],strict=True):
            assert before[0]==after[0]
            if before!=after:
                changes[before[0]]+=1
    record=dict(control=reference.name,trial=folder.name,poses=len(a),visible=len(b[0]['geometry']),
                changed=changes,served=read(folder,'served'))
    print('Identical skeleton, pose and visible lists',len(a),'poses,',len(changes),'changed names',flush=True)
    (folder/'pair415.json').write_text(json.dumps(record,indent=2))
    return record

def remount():
    def edit(code,probe,out):
        expr=probe[:probe.index(" const plan=")]+"""
 const v=views[0],samples=[];
 function tick(now){
  fixed.pump(now);
  while(fixed.due())fixed.pump(now);
  fixed.render();
  const parts=v.meshes.filter(e=>e.mesh.visible);
  for(const {mesh} of parts)if(!mesh.geometry.attributes.position.array.every(Number.isFinite))throw Error(mesh.name);
  samples.push({now,draws:renderer.info.render.calls,triangles:renderer.info.render.triangles,
   jobs:Object.fromEntries(Object.entries(live415).map(([name,x])=>[name,[x.sent,x.done,x.errors]]))});
 }
 let now=1000;
 for(const [key,style] of [['pack','original'],['pack','off'],['pack','original'],
                           ['bottoms','off'],['bottoms','original'],['middle','off'],['middle','original']]){
  asset.outfit.set(key,style);applyVisibility();
  tick(now);now+=1000/30;
  tick(now);now+=1000/30;
 }
 return {summary:samples.map(s=>s.draws),samples};
})()"""
        return code.replace(json.dumps(probe),json.dumps(expr))
    out=run(True,True,ROOM,False,edit)
    r=read(out,'result')['samples']
    assert len(r)==14 and r[0]['draws']==r[4]['draws']==r[-1]['draws']==430
    assert r[2]['draws']<430 and r[6]['draws']<430 and r[10]['draws']<430
    assert all(a==b and not c for row in r for a,b,c in row['jobs'].values())
    print(out.name,'Mount, removal and restoration complete',flush=True)
    return out

if __name__=='__main__':
    check(live=True)
    if sys.argv[1:]==['--mount']:
        remount()
    else:
        compare(ROOM/sys.argv[1] if sys.argv[1:] else view415.shot(ROOM,[['pet_s',8],['climb_move',15]]))
