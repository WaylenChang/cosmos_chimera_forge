import stage423 as stage, trace420 as tr, json,sys,numpy as np
from pathlib import Path
from unittest.mock import patch
def capture(room,plan):
    extra="""
    const rails=[],caps=[];
    v.clone.traverseVisible(m=>{
     if(!m.isSkinnedMesh||!m.name.startsWith('Shoulder'))return;
     const n=m.geometry.attributes.position.count;
     if(n!==2137&&n!==2140)return;
     caps.push(m);
    });
    if(caps.length!==2)throw Error('missing cap');
    const binding=window.stitchAudit423??=[];
    snapshots.at(-1).rails=rails;
    snapshots.at(-1).roots=v.fabric26.parts.filter(({mesh:m})=>m.visible&&m.geometry.attributes.position.count===4674).map(({mesh:m})=>Array.from({length:16},(_,r)=>point(m,57*r).toArray()));
    const gaps=[];
    for(const [i,m] of caps.entries()){
     const ids=m.geometry.index.array,tri=new THREE.Triangle(),near=new THREE.Vector3();
     const pts=Array.from({length:m.geometry.attributes.position.count},(_,k)=>point(m,k));
     for(const face of snapshots.at(-1).roots.slice(2*i,2*i+2)){
      const targets=[];
      rails.push([pts.length,targets]);
      gaps.push(face.map((x,r)=>{
       const slot=gaps.length*16+r;
       let index=-1;
       let best=Infinity;
       const v=new THREE.Vector3(...x);
       for(let t=0;t<ids.length;t+=3){
        tri.set(pts[ids[t]],pts[ids[t+1]],pts[ids[t+2]]);
        tri.closestPointToPoint(v,near);
        const d=v.distanceToSquared(near);
        if(d<best){best=d;index=t;}
       }
       if(!binding[slot]){
        tri.set(pts[ids[index]],pts[ids[index+1]],pts[ids[index+2]]);
        tri.closestPointToPoint(v,near);
        binding[slot]=[index,tri.getBarycoord(near,new THREE.Vector3()).toArray()];
       }
       const [t,w]=binding[slot];
       targets.push(w.reduce((a,b,k)=>a.addScaledVector(pts[ids[t+k]],b),new THREE.Vector3()).toArray());
       return 1000*Math.sqrt(best);
      }));
     }
    }
    snapshots.at(-1).gaps=gaps;
    """
    with patch.object(tr,'SAMPLE',tr.SAMPLE+extra),patch.object(tr.check419,'PLAN',plan):
        return tr.capture(room)
def report(folder):
    data=tr.read(folder,'result')['snapshots']
    assert tr.read(folder,'served')['studio.js']==stage.release.digest(stage.ROOM/'studio.js')
    out={}
    for clip in dict.fromkeys(r['clip'] for r in data):
        rows=[r for r in data if r['clip']==clip]
        assert [r['j'] for r in rows]==list(range(len(rows)))
        if clip in ('chr_walk','chr_run','chr_getup','chr_atk_axe_1h_dash'):
            path=('cloth421/match1798223815589703400' if clip in ('chr_walk','chr_run') else 'cloth420/match1798221778911625300')
            ref=[r for r in tr.read(stage.ROOM.parent/path,'result')['snapshots'] if r['clip']==clip]
            assert len(rows)==len(ref)
            for u,v in zip(rows,ref):
                assert all(u[k]==v[k] for k in ('j','clock','bones','phase'))
        roots=np.array([r['roots'] for r in rows])
        rails=np.array([[p[1] for p in r['rails']] for r in rows])
        p=np.array([[q[1] for q in r['panels']] for r in rows]).reshape(len(rows),4,21,15,3)
        def direction(x):
            return x[:,::2]-x[:,1::2]
        def angle(a,b):
            return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),(a*b).sum(-1)))
        front=direction(rails[:,:,15])
        stats=tr.metrics(rows)
        stats.update(gapMaxMm=np.max([r['gaps'] for r in rows],axis=(0,2)).tolist(),
            landmarkSlipMaxMm=(1000*np.linalg.norm(np.diff(roots-rails,axis=0),axis=-1)).max((0,2)).tolist(),
            railAngleMaxDeg=angle(front,direction(roots[:,:,15])).max(0).tolist(),
            adjacentAngleMaxDeg=angle(front,direction(p[:,:,7,1])).max(0).tolist(),
            wraps=[r['j'] for i,r in enumerate(rows) if i and r['phase']<rows[i-1]['phase']])
        out[clip]=stats
        print(clip,{k:v for k,v in stats.items() if k in ['gapMaxMm','railAngleMaxDeg','landmarkSlipMaxMm','adjacentAngleMaxDeg','wraps','reverse','tip']})
    (folder/'seams423.json').write_text(json.dumps(out,indent=2))
    return out
