"""Render the designed 443 bow mechanics with the actual mixer in the fitting room."""

import json
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion439_grip as grip
from motion429_rig import require

ARROW = ("shaft", "tip", "fletching")
HOOK = """
 const bowData446=PAYLOAD446;
 function unmount446(v){
    if(!v.bow446)return;
    const {rig,parts}=v.bow446;
    rig.parent?.remove(rig);
    for(const {mesh} of parts){mesh.geometry.dispose();mesh.material.dispose()}
    v.bow446=null;v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
    if(v===views[0])message.textContent='';
 }
 function fire446(v){
   if(!['body','dressed'].includes(state.layer)||prop.value==='off'){unmount446(v);return}
   const key=v.clip.name,track=bowData446.tracks[key];
   if(!v.bow446){
     clearGrip(v);v.studioProp?.parent?.remove(v.studioProp);
     const rig=new THREE.Group(),arrow=new THREE.Group(),parts=[];
     rig.name='Longbow446';arrow.name='Shaft446';
     rig.userData.prop431=arrow.userData.prop431=true;
     rig.add(arrow);v.clone.add(rig);
     const bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;
     for(const [name,data] of Object.entries(bowData446.geometry)){
       const geo=new THREE.BufferGeometry(),samples=data.positions.map(s=>new Float32Array(bytes(s)));
       geo.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(data.index)),1));
       geo.setAttribute('position',new THREE.BufferAttribute(samples[0].slice(),3));
       geo.setAttribute('color',new THREE.BufferAttribute(new Float32Array(bytes(data.color)),3));
       const mesh=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.72,side:THREE.DoubleSide}));
       mesh.userData.prop431=true;mesh.name=name;mesh.frustumCulled=false;
       (bowData446.arrow.includes(name)?arrow:rig).add(mesh);
       parts.push({mesh,samples});
     }
     v.bow446={rig,arrow,parts};v.studioProp=rig;v.studioPropId=rig.name;
   }
   v.gripClip=key;
   const {rig,arrow,parts}=v.bow446;
   const x=Math.max(0,Math.min(track.length-1,30*v.mixer.existingAction(v.clip).time));
   const i=Math.floor(x),j=Math.min(track.length-1,i+1),u=x-i,a=track[i],b=track[j];
   function pose(obj,p,q){
     obj.position.fromArray(a[p]).lerp(new THREE.Vector3().fromArray(b[p]),u);
     obj.quaternion.fromArray(a[q]).slerp(new THREE.Quaternion().fromArray(b[q]),u);
   }
   pose(rig,'p','q');pose(arrow,'ap','aq');
   arrow.visible=!!a.visible;
   const draw=a.draw+(b.draw-a.draw)*u;
   for(const {mesh,samples} of parts){
     const s=draw*(samples.length-1),k=Math.floor(s),r=s-k;
     const start=samples[k],end=samples[Math.min(k+1,samples.length-1)];
     const attr=mesh.geometry.attributes.position,out=attr.array;
     for(let k=0;k<out.length;k++)out[k]=start[k]+(end[k]-start[k])*r;
     attr.needsUpdate=true;mesh.geometry.computeVertexNormals();
   }
   rig.updateWorldMatrix(true,true);
   if(v===views[0])message.textContent='長弓 · '+bowData446.labels[key];
 }
"""


def keys(data):
    keys = []
    for i, d in enumerate(data["draw"]):
        r = data["rotation"][i]
        origin = data["origin"][i]
        u = grip.mechanism(d)["nock"]
        require(np.linalg.norm(origin + r @ u - data["nock"][i]) < 1e-6, "nock")
        p = r.T @ (data["arrow_nock"][i] - origin)
        axis = r.T @ (data["arrow_tip"][i] - data["arrow_nock"][i]) / grip.LENGTH
        require(abs(np.linalg.norm(axis) - 1) < 1e-6, "arrow")
        turn = R.align_vectors(axis, [0, 0, 1])[0]
        keys.append(
            dict(
                p=origin.tolist(),
                q=R.from_matrix(r).as_quat().tolist(),
                draw=float(d),
                visible=bool(data["arrow_visible"][i]),
                ap=(p - turn.apply(u)).tolist(),
                aq=turn.as_quat().tolist(),
            )
        )
    return keys


def patch(s, data):
    tracks = {k: keys(v) for k, v in data.items()}
    payload = dict(
        geometry=grip.payload(),
        arrow=ARROW,
        tracks=tracks,
        labels=dict(zip(tracks, ["搭箭", "拉弓", "瞄準", "放箭"])),
    )

    def change(a, b):
        nonlocal s
        require(s.count(a.encode()) == 1, a)
        s = s.replace(a.encode(), b.encode())

    k = " function clearGrip(view){"
    change(
        k,
        HOOK.replace(
            "PAYLOAD446", json.dumps(payload, separators=(",", ":"), allow_nan=False)
        )
        + k
        + "\n  unmount446(view);",
    )
    k = "   if(meta?.rainProfile==='amemori_sumiha'&&view.clip?.name==='chr_gather_dig'){"
    change(
        k,
        """   if(view.bow446&&!bowData446.tracks[view.clip?.name])unmount446(view);
   if(meta?.rainProfile==='amemori_sumiha'&&bowData446.tracks[view.clip?.name]){
    fire446(view);
   }else """
        + k,
    )
    change(
        "const climbStart=",
        "const climbStart="
        + json.dumps([k[4:] for k in tracks])
        + ".includes(startup)||",
    )
    return s.replace("445 · 空手避碰與手腕".encode(), "446 · 弓箭四階段".encode())


def detail(js):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "...(clip.endsWith('release')?[0,5,6,7,8,12,18,n-1]:[0,3,7,10,14,18,21,n-1])",
        )
        .replace(
            "const focus=at('Hips').lerp(at('Head'),.12);",
            "const focus=at('Hips').lerp(at('Head'),.22);focus.z+=.25;",
        )
        .replace("side?.156:1.22", "side?.158:1.31")
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[.65,0,3],[-3,0,0],[2,.65,1],[-2,.65,1]",
        )
        .replace(
            "frames.push({clock,",
            """const {rig,arrow}=v.bow446;
        if(!rig.visible)throw Error('No bow');
        const inv=v.clone.matrixWorld.clone().invert();
        const model=o=>inv.clone().multiply(o.matrixWorld).toArray();
        frames.push({bow:model(rig),arrow:model(arrow),visible:arrow.visible,left:model(v.bones.get('LeftHand')),right:model(v.bones.get('RightHand')),clock,""",
        )
    )


def check(root, name):
    frames = json.loads((root / "views" / (name + ".json")).read_bytes())["frames"]
    q = np.load(root / (name + ".npz"))
    require(len(frames) == len(q["time"]) - 1, "duration")

    def m(k):
        return np.array([row[k] for row in frames]).reshape(-1, 4, 4).transpose(0, 2, 1)

    bow = m("bow")
    arrow = m("arrow")

    def err(a, b):
        return float(np.linalg.norm(a - b, axis=1).max() * 1000)

    nock = np.array([grip.mechanism(d)["nock"] for d in q["draw"][:-1]])
    actual = arrow[:, :3, 3] + np.einsum("nij,nj->ni", arrow[:, :3, :3], nock)
    left = grip.mechanism(0)["Left"][:3, 3]
    metrics = dict(
        bow_mm=err(bow[:, :3, 3], q["origin"][:-1]),
        arrow_mm=err(actual, q["arrow_nock"][:-1]),
        tip_mm=err(actual + grip.LENGTH * arrow[:, :3, 2], q["arrow_tip"][:-1]),
        left_mm=err((np.linalg.inv(bow) @ m("left"))[:, :3, 3], left),
    )
    require(
        max(metrics.values()) < 0.05
        and np.array_equal([f["visible"] for f in frames], q["arrow_visible"][:-1]),
        str(metrics),
    )
    print(name, metrics)
    return metrics
