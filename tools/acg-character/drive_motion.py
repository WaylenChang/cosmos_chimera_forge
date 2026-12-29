"""Build a read-only Drive motion catalog for the 81/82 fitting room."""
import argparse
import hashlib
import json
import shutil
import struct
import zipfile
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from fit_release import BASE, SOURCE, room

OUT = BASE / "drive83"
PORT = 18844
IDENTITY = Rotation.identity()


def sources(root):
    for file in sorted(root.rglob("*")):
        path = file.relative_to(root).as_posix()
        if file.suffix in (".glb", ".bvh"):
            yield path, file.read_bytes()
        elif file.suffix == ".zip":
            with zipfile.ZipFile(file) as archive:
                for item in archive.infolist():
                    if item.filename.endswith((".glb", ".bvh")):
                        yield path + "/" + item.filename, archive.read(item)


def glb(data):
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20+size])
    nodes = doc["nodes"]
    if len(nodes) in (4, 7) and all("Socket" in n["name"] or n["name"].endswith("_Root") for n in nodes):
        return None

    def read(index):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        width = dict(SCALAR=1, VEC3=3, VEC4=4)[a["type"]]
        assert "byteStride" not in view
        assert a["componentType"] == 5126 or (a["componentType"] == 5122 and a["normalized"])
        offset = size + 28 + view.get("byteOffset", 0) + a.get("byteOffset", 0)
        if a["componentType"] == 5122:
            ints = np.frombuffer(data, "<i2", width*a["count"], offset).reshape(-1,width)
            return np.maximum(-1, ints.astype(float)/32767)
        return np.frombuffer(data, "<f4", width*a["count"], offset).reshape(-1, width)

    anim, = doc["animations"]
    channels = {}
    for ch in anim["channels"]:
        s = anim["samplers"][ch["sampler"]]
        target = ch["target"]
        channels[target["node"], target["path"]] = (read(s["input"]).ravel(), read(s["output"]), s.get("interpolation","LINEAR"))
    times = np.unique(np.concatenate([v[0] for v in channels.values()]))

    def sample(i, prop, default):
        if (i, prop) not in channels:
            return np.array(nodes[i].get(prop, default))
        t, v, mode = channels[i, prop]
        if np.array_equal(t, times):
            return v
        if mode == "STEP" or len(t) == 1:
            return v[np.maximum(0, np.searchsorted(t, times, "right")-1)]
        if prop == "rotation":
            return Slerp(t, Rotation.from_quat(v))(times.clip(t[0], t[-1])).as_quat()
        return np.stack([np.interp(times,t,x) for x in v.T], axis=1)

    parents = {child:i for i,n in enumerate(nodes) for child in n.get("children", [])}
    rig = {}
    for i,n in enumerate(nodes):
        parent = nodes[parents[i]]["name"] if i in parents else None
        rig[n["name"]] = (parent, np.array(n.get("translation",[0]*3)), Rotation.from_quat(n.get("rotation",[0,0,0,1])),
                          sample(i,"translation",[0]*3), Rotation.from_quat(sample(i,"rotation",[0,0,0,1])))
    return times, rig


def bvh(data):
    head, motion = data.decode("utf8").split("MOTION")
    frames, dt, values = motion.strip().split("\n", 2)
    times = np.arange(int(frames.split()[-1])) * float(dt.split()[-1])
    rows = np.fromstring(values, sep=" ").reshape(len(times), -1)
    stack, rig, column = [], {}, 0
    for line in head.splitlines():
        parts = line.split()
        if not parts:
            continue
        token = parts[0]
        if token in ("ROOT","JOINT","End"):
            stack.append(parts[1])
        elif token == "}":
            stack.pop()
        elif token == "OFFSET":
            offset = np.array(parts[1:], float)
        elif token == "CHANNELS":
            width = int(parts[1])
            angles = rows[:,column+width-3:column+width]
            translation = rows[:,column:column+3] if width == 6 else offset
            order = "".join(p[0] for p in parts[-3:])
            rig[stack[-1]] = (stack[-2] if len(stack)>1 else None, offset, IDENTITY, translation,
                              Rotation.from_euler(order, angles, degrees=True))
            column += width
    assert column == rows.shape[1] and not stack
    return times, rig


def mapping(rig):
    result = dict(root="Root", pelvis="Hips", hips="Hips", spine_01="Spine", spine_02="Chest",
                  spine_03="UpperChest", neck_01="Neck", head="Head", spine="Spine", chest="Chest")
    if "LowerBack" in rig:
        result.update(LowerBack="Spine", Spine="Chest", Spine1="UpperChest")
    for side in ("Left","Right"):
        letter = side[0].lower()
        for dst, names in dict(Shoulder="Shoulder clavicle",UpperArm="Arm upperarm",
                               LowerArm="ForeArm lowerarm",Hand="Hand hand",UpperLeg="UpLeg thigh upperleg",
                               LowerLeg="Leg calf lowerleg",Foot="Foot foot",Toes="Toes ToeBase ball toes").items():
            for name in names.split():
                for key in [side+name, name+"_"+letter, name+"."+letter]:
                    result[key] = side+dst
        for finger in ("Index","Middle","Ring","Little","Thumb"):
            for i,part in enumerate(("Proximal","Intermediate","Distal"),1):
                dst = side+finger+part
                result[side+"Hand"+finger+str(i)] = dst
                result[finger.lower().replace("little","pinky")+f"_0{i}_{letter}"] = dst
    return {k:result.get(k,k) for k in rig if k in result or k in
            ("Root","Hips","Spine","Chest","UpperChest","Neck","Head") or k.startswith("Socket_")}


def convert(times, rig):
    # Express rotations as world-space changes from the donor bind pose.
    # Recipient bone axes are applied on mount, independently for each role.
    mapped = mapping(rig)
    world = {None:(IDENTITY, IDENTITY, np.zeros(3), np.zeros(3))}
    def fk(key):
        if key not in world:
            parent, offset, bind, pos, rot = rig[key]
            b, r, t, p = fk(parent)
            world[key] = b*bind, r*rot, t+b.apply(offset), p+r.apply(pos)
        return world[key]

    rotations = {}
    cmu = "LHipJoint" in rig
    for key,name in mapped.items():
        b,r,t,p = fk(key)
        delta = r*b.inv()
        if cmu and name.endswith(("UpperLeg","LowerLeg")):
            # CMU's zero pose splays both leg chains outwards.
            child = key.replace("UpLeg","Leg") if "UpLeg" in key else key.replace("Leg","Foot")
            x,y,z = rig[child][1]
            delta = delta*Rotation.from_euler("z",np.arctan2(x,-y))
        rotations[name] = np.broadcast_to(delta.as_quat(), (len(times),4))
        if name == "Hips":
            hips = np.broadcast_to(p,(len(times),3)).copy()
            height = t[1]
    if cmu:
        height = sum(np.linalg.norm(rig[n][1]) for n in ("LeftLeg","LeftFoot"))-rig["LeftUpLeg"][1][1]+0.8
    if not height:
        height = hips[0,1]
    assert height > 0 and len(times)>1 and np.all(np.diff(times)>0)
    hips[:,[0,2]] -= hips[0,[0,2]]
    hips /= height
    assert {"LeftHand","RightHand","LeftFoot","RightFoot","Hips"} <= rotations.keys()
    values = np.column_stack([times-times[0],hips,*rotations.values()]).astype("<f4")
    assert np.isfinite(values).all()
    return list(rotations), values.tobytes()


def build(root):
    folder = OUT / "tracks"
    folder.mkdir(exist_ok=True, parents=True)
    clips, support, failures = [], [], []
    for path, data in sources(root):
        try:
            parsed = glb(data) if path.endswith(".glb") else bvh(data)
            if not parsed:
                support.append(path)
                continue
            times, rig = parsed
            names, payload = convert(times,rig)
            key = hashlib.sha256(payload).hexdigest()
            file = folder / (key+".bin")
            if not file.exists():
                file.write_bytes(payload)
            clips.append(dict(path=path, key=key, bones=names, frames=len(times), duration=float(times[-1]-times[0])))
        except Exception as error:
            failures.append([path,repr(error)])
    print(len(clips),len(support),len(failures),failures[:3],flush=True)
    (OUT/"failures.json").write_text(json.dumps(failures))
    if failures or not clips:
        raise ValueError("Incomplete catalog")
    (OUT/"motions.json").write_text(json.dumps(dict(clips=clips,support=support),separators=(",",":")))



def install_pose_test(player):
    """Keep Amemori's authored cycle and sample each other fitting rig separately."""
    before = """  const enabled=currentKey?.endsWith('chr_protagonist_amemori_sumiha:astra_fit')&&asset?.model.userData.rainProfile==='amemori_sumiha';"""
    after = """  const role=asset?.model.userData.rainProfile;
  const enabled=['roen','yeh_chengxi','amemori_sumiha'].includes(role)&&
    currentKey==='local:chr_protagonist_'+role+':astra_fit';
  const authored=role==='amemori_sumiha';"""
    helper = """
 function roleCycle(model,idle){
  const poses=new Map();
  model.traverse(b=>{
   if(!b.isBone)return;
   const rest=[...b.position.toArray(),...b.quaternion.toArray(),...b.scale.toArray()];
   poses.set(b.name,[b.name,rest,rest.slice()]);
  });
  const offsets={position:0,quaternion:3,scale:7};
  for(const track of idle.tracks){
   const {nodeName,propertyName}=THREE.PropertyBinding.parseTrackName(track.name);
   const pose=poses.get(nodeName);
   if(!pose||!(propertyName in offsets))throw Error('Unknown idle binding '+track.name);
   const value=track.createInterpolant().evaluate(0);
   pose[2].splice(offsets[propertyName],value.length,...value);
  }
  return makeClip(poses.values());
 }
"""
    replacements = [
        (before, after),
        (" function makeClip(bones){", helper+" function makeClip(bones){"),
        ("  if(!clip){", "  if(authored&&!clip){"),
        ("asset.actualClips.set(id,clip);", "asset.actualClips.set(id,authored?clip:roleCycle(asset.model,asset.clips.idle));"),
        ("return view.clip?.name===name||gait.has(view.clip?.name)",
         "return asset?.model.userData.rainProfile==='amemori_sumiha'&&(view.clip?.name===name||gait.has(view.clip?.name))"),
        ("T-pose ↔ 待機 · 袖擺", "T 姿勢 ↔ 待機 · 測試"),
    ]
    for old, new in replacements:
        if player.count(old)!=1:
            raise ValueError("Pose test hook changed: "+old)
        player=player.replace(old,new)
    return player


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",type=Path)
    parser.add_argument("--serve",action="store_true")
    args = parser.parse_args()
    if args.build:
        build(args.build)
    if args.serve:
        catalog = json.loads((OUT/"motions.json").read_bytes())
        stage = OUT / "room84"
        stage.mkdir(exist_ok=True)
        seat, rain = BASE/"seat81c3pack", BASE/"rain82cpack"
        for folder in (seat, rain):
            receipt = json.loads((folder/"review/served.json").read_bytes())
            for name, expected in receipt.items():
                src = folder/name.replace("-astra_fit","")
                if hashlib.sha256(src.read_bytes()).hexdigest() != expected:
                    raise ValueError(f"Changed source {src}")
                if name.endswith(".glb"):
                    shutil.copyfile(src, stage/src.name)

        # 82cpack is 81c3pack with an Amemori-only refit. Refuse any
        # additional change to the shared player until it has been reviewed.
        player = (rain/"studio.js").read_text(encoding="utf8")
        base = (seat/"studio.js").read_text(encoding="utf8").replace(seat.name,rain.name)
        start = player.index("  // Refit before copying the two seam owners")
        end = player.index("  const src=coat.geometry.attributes;",start)
        if player[:start]+player[end:] != base:
            raise ValueError("Unexpected shared player change")
        version = "(character.value.endsWith('amemori_sumiha')?'82cpack':'81c3pack')"
        player = player.replace("'rain82cpack · 手繪柔光'",version+"+' · 手繪柔光'")
        player = player.replace("'本機試衣 · rain82cpack'","'本機試衣 · '+"+version)
        player = player.replace("const label=id===sleeveCycle47.name?", "const label=view.clip?.driveAction?'Drive · '+view.clip.driveAction:id===sleeveCycle47.name?")
        player = player.replace("const clip=view.clip?.name;", "const clip=view.clip?.driveAction||view.clip?.name;")
        player = player.replace("let isolate=true;", "let isolate=false;").replace("toggle.textContent='還原遮擋物';", "toggle.textContent='隱藏遮擋物';")
        (stage/"studio.js").write_text(install_pose_test(player),encoding="utf8")
        (stage/"stage.json").write_text(json.dumps(dict(port=PORT)))
        runner = (rain/"verify.cjs").read_bytes().replace(b":18841/",f":{PORT}/".encode())
        (stage/"verify.cjs").write_bytes(runner)
        # Scope the icon integration to this room only.
        ui = (Path(__file__).parents[1]/"character-room/room.js").read_text(encoding="utf8")
        hook = " new MutationObserver(renderClips)"
        if ui.count(hook)!=1:
            raise ValueError("Room clip hook changed")
        ui = ui.replace(hook," window.driveUI={groups,classify,iconFor,decorateAction,renderClips};"+hook)
        ui = ui.replace("originalControls();syncClipButtons()","originalControls();syncClipButtons();window.driveUI?.sync?.()")
        ui = ui.replace("  syncClipButtons();\n };","  syncClipButtons();window.driveUI?.mount?.();\n };")
        (stage/"room.js").write_text(ui,encoding="utf8")
        with room(stage) as server:
            for p in [*SOURCE.glob("*.bin"),SOURCE/"original.json",stage/"room.js"]:
                server.room_overrides["/"+p.name] = p
            server.room_layers.append("drive-motion")
            server.room_overrides["/drive-motion.js"] = Path(__file__).with_suffix(".js")
            server.room_overrides["/motions.json"] = OUT/"motions.json"
            for item in catalog["clips"]:
                filename = item["key"]+".bin"
                file = OUT/"tracks"/filename
                if file.stat().st_size != item["frames"]*(4+4*len(item["bones"]))*4:
                    raise ValueError(item["path"])
                server.room_overrides["/tracks/"+filename] = file
            print("Ready", PORT, len(catalog["clips"]), flush=True)
            server.serve_forever()
