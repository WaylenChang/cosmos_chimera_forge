"""Register the original rigid spade on the same mixer clock as the hand tracks."""

import base64
import json
import numpy as np
from scipy.spatial.transform import Rotation as R
import motion434_spade as tool
from motion429_rig import require

HOOK = """
 const digKit441=PAYLOAD441;
 function drop441(v){
    if(!v.dig441)return;
    for(const m of Object.values(v.dig441)){
      m.parent?.remove(m);m.geometry.dispose();m.material.dispose();
    }
    v.dig441=null;v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
    if(v===views[0])message.textContent='';
 }
 function shovel441(v){
    if(!['body','dressed'].includes(state.layer)||prop.value==='off'){
      drop441(v);return;
    }
    const data=digKit441;
    if(!v.dig441){
      clearGrip(v);v.studioProp?.parent?.remove(v.studioProp);
      v.gripClip='chr_gather_dig';
      const mesh=new THREE.BufferGeometry();
      for(const k of ['position','normal','color']){
        const array=new Float32Array(Uint8Array.from(atob(data[k]),c=>c.charCodeAt(0)).buffer);
        mesh.setAttribute(k,new THREE.BufferAttribute(array,3));
      }
      const shovel=new THREE.Mesh(mesh,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.66,metalness:.22,side:THREE.DoubleSide}));
      const ground=new THREE.Mesh(new THREE.CylinderGeometry(.32,.34,.042,32),new THREE.MeshStandardMaterial({color:0x866246,flatShading:true}));
      ground.position.set(-.105,-.021,.50);
      shovel.name='GardenSpade441';
      for(const m of [ground,shovel]){
        m.userData.prop431=true;v.clone.add(m);
      }
      v.dig441={shovel,ground};v.studioProp=shovel;v.studioPropId='GardenSpade441';
    }
    const t=Math.max(0,Math.min(data.points.length-1,v.mixer.existingAction(v.clip).time*30));
    const i=Math.floor(t),j=Math.min(i+1,data.points.length-1),u=t-i;
    const {shovel}=v.dig441;
    shovel.position.fromArray(data.points[i]).lerp(new THREE.Vector3().fromArray(data.points[j]),u);
    shovel.quaternion.fromArray(data.quats[i]).slerp(new THREE.Quaternion().fromArray(data.quats[j]),u);
    shovel.updateWorldMatrix(true,false);
    if(v===views[0])message.textContent='挖土 · 方鏟與踏板';
 }
"""


def patch(s, keys):
    p, n, c = tool.mesh().arrays()
    payload = {
        k: base64.b64encode(x.astype("<f4").tobytes()).decode()
        for k, x in zip(["position", "normal", "color"], [p, n, c])
    }
    payload.update(
        points=keys["edge"].tolist(),
        quats=R.from_matrix(keys["rotation"]).as_quat().tolist(),
    )

    def change(k, v):
        nonlocal s
        require(s.count(k.encode()) == 1, k)
        s = s.replace(k.encode(), v.encode())

    k = " function clearGrip(view){"
    change(
        k,
        HOOK.replace("PAYLOAD441", json.dumps(payload, separators=(",", ":")))
        + k
        + "\n  drop441(view);",
    )
    k = "   if(meta?.rainProfile==='amemori_sumiha'&&view.clip?.name==='chr_perfect_block'){"
    change(
        k,
        """   if(view.dig441 && view.clip?.name!=='chr_gather_dig')drop441(view);
   if(meta?.rainProfile==='amemori_sumiha'&&view.clip?.name==='chr_gather_dig'){
    shovel441(view);
   }else """
        + k,
    )
    change("const climbStart=", "const climbStart=startup==='gather_dig'||")
    return s.replace("438 · 劍盾與伐木複核".encode(), "441 · 挖土試作".encode())


def detail(js):
    return (
        js.replace(
            "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
            "0,22,31,40,47,60,87,115,140,169",
        )
        .replace(
            "const focus=at('Hips').lerp(at('Head'),.12);",
            "const focus=at('Hips').lerp(at('Head'),.10);focus.z+=.38;focus.x+=.22;",
        )
        .replace("side?.156:1.22", "side?.164:1.24")
        .replace(
            "[0,0,3],[3,0,0],[2,.55,2],[-2,.55,2]",
            "[0,.18,3],[-3,.16,0],[2,.96,2],[-2,.51,2]",
        )
        .replace(
            "frames.push({clock,",
            """const obj=v.dig441.shovel;
        if(!obj.visible)throw Error('No shovel');
        const inv=v.clone.matrixWorld.clone().invert();
        const model=o=>inv.clone().multiply(o.matrixWorld).toArray();
        frames.push({spade:model(obj),left:model(v.bones.get('LeftHand')),right:model(v.bones.get('RightHand')),clock,""",
        )
    )


def check(keys, root):
    frames = json.loads((root / "views/chr_gather_dig.json").read_bytes())["frames"]
    require(len(frames) == 170, "clock")

    def mats(k):
        return np.array([r[k] for r in frames]).reshape(-1, 4, 4).transpose(0, 2, 1)

    m = mats("spade")
    error = np.linalg.norm(m[:, :3, 3] - keys["edge"][:-1], axis=1)
    require(
        error.max() < 0.00001
        and abs(m[:, :3, :3] - keys["rotation"][:-1]).max() < 0.0001,
        "shovel mount",
    )
    metrics = {"tool_mm": float(1000 * error.max())}
    for side in ["left", "right"]:
        p = (np.linalg.inv(m) @ mats(side))[:, :3, 3]
        r = np.linalg.norm(
            (p - [0, tool.BAR, 0])[:, 1:] if side == "left" else p[:, [0, 2]], axis=1
        )
        metrics[side + "_radial_error_mm"] = float(
            abs(r - np.hypot(0.066, 0.0385)).max() * 1000
        )
    print(metrics)
    (root / "mounted.json").write_text(json.dumps(metrics, indent=2))
    require(max(metrics.values()) < 0.12, "grip")
