"""Shield break one-shot, visible until the observed shatter phase."""

import json
import shutil
import sys
import numpy as np
import motion452_stage as prev
from motion430_stage import MODEL, ENTRY, release, room, require
from motion429_expand import append_glb
from motion450_replace import tracks
from human_deformation import read

STAGE = prev.STAGE.with_name("motion457")
OUT = prev.OUT.with_name("motion457")
META = STAGE / "457.json"
PORT = 19269
URL = f"http://127.0.0.1:{PORT}"
NAME = "chr_shield_break"
HOOK = """
 const breakKit457=DATA457;
 function drop457(v){
    const m=v.shield457;
    if(!m)return;
    m.parent?.remove(m);m.geometry.dispose();m.material.dispose();
    v.shield457=null;v.studioProp=null;v.studioPropId=undefined;v.gripClip=undefined;
    if(v===views[0])message.textContent='';
 }
 function break457(v){
    if(!['body','dressed'].includes(state.layer)||prop.value==='off'){drop457(v);return}
    if(!v.shield457){
      clearGrip(v);v.studioProp?.parent?.remove(v.studioProp);
      const node=v.bones.get('LeftHand'),g=new THREE.BufferGeometry(),data=breakKit457;
      const decode=(b,T)=>new T(Uint8Array.from(atob(b),ch=>ch.charCodeAt(0)).buffer);
      for(const k of ['position','normal','color'])g.setAttribute(k,new THREE.BufferAttribute(decode(data[k],Float32Array),3));
      g.setIndex(new THREE.BufferAttribute(decode(data.index,Uint16Array),1));
      const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,metalness:.3,roughness:.58}));
      m.userData.prop431=true;m.name='Shield457';m.matrix.fromArray(data.mount);
      m.matrix.decompose(m.position,m.quaternion,m.scale);m.matrixAutoUpdate=false;node.add(m);
      v.shield457=m;v.studioProp=m;v.studioPropId=m.name;v.gripClip='chr_shield_break';
    }
    const t=30*v.mixer.existingAction(v.clip).time;
    if(t>=BREAK457-1e-5)v.shield457.userData.broken=true;
    v.shield457.visible=!v.shield457.userData.broken;
    v.shield457.updateWorldMatrix(true,false);
    if(v===views[0])message.textContent=v.shield457.visible?'左手持盾':'盾破 · 放手回穩';
 }
"""


def hook(raw, hook, names, cleanup, branch, call):
    def edit(k, v):
        nonlocal raw
        require(raw.count(k.encode()) == 1, k)
        raw = raw.replace(k.encode(), v.encode())

    k = " function clearGrip(view){"
    edit(k, hook + k + "\n  " + cleanup + "(view);")
    k = "   if(meta?.rainProfile==='amemori_sumiha'&&bowData446.tracks[view.clip?.name]){"
    match = json.dumps(names) + ".includes(view.clip?.name)"
    edit(
        k,
        "   if(view."
        + branch
        + "&&!"
        + match
        + ")"
        + cleanup
        + "(view);\n   if(meta?.rainProfile==='amemori_sumiha'&&"
        + match
        + "){"
        + call
        + "(view)}else "
        + k,
    )
    edit(
        "const climbStart=",
        "const climbStart="
        + json.dumps([k[4:] for k in names])
        + ".includes(startup)||",
    )
    return raw


def assemble(
    parent,
    folder,
    out,
    manifest,
    port,
    meta,
    glb,
    js,
    names,
    replacements=(),
    *,
    compact=False,
):
    import subprocess

    url = f"http://127.0.0.1:{port}"
    _, src, _ = read(parent.STAGE / MODEL)
    before = len(src["animations"])
    after = before + len(names)
    if compact:
        from motion528_pack import prune, read_parts

        incoming = read_parts(glb)[0]["animations"]
        require(
            len(incoming) == before == after
            and all(
                c["name"] == o["name"] and (c["name"] in replacements or c == o)
                for c, o in zip(incoming, src["animations"], strict=True)
            ),
            "changed input catalog",
        )
        glb = prune(glb, out / "prune.json", count=before)
        del incoming

    def populate(dst):
        for k in meta["inputs"]:
            path = dst / k
            if k == MODEL:
                path.write_bytes(glb)
            elif k == "studio.js":
                path.write_bytes(js)
                subprocess.run(["node", "--check", str(path)], check=True)
            elif k == "verify.cjs":
                code = (
                    (parent.STAGE / k)
                    .read_text()
                    .replace(parent.URL, url)
                    .replace(
                        f"actualClips.size==={before + 1}",
                        f"actualClips.size==={after + 1}",
                    )
                )
                require(
                    url in code and f"actualClips.size==={after + 1}" in code,
                    "viewer route",
                )
                path.write_bytes(code.encode())
            else:
                if path.suffix in (".bin", ".glb"):
                    # Pinned stage files are immutable. Write revisions only in fresh sibling paths.
                    path.hardlink_to(parent.STAGE / k)
                else:
                    shutil.copyfile(parent.STAGE / k, path)
        (dst / "stage.json").write_text(json.dumps(dict(port=port)))
        info = dict(
            inputs={k: release.digest(dst / k) for k in meta["inputs"]}, generated={}
        )
        (dst / manifest.name).write_text(json.dumps(info, indent=2))

    def confirm(dst=folder):
        require(
            (dst / MODEL).read_bytes() == glb
            and (dst / "studio.js").read_bytes() == js,
            "stage already exists with different inputs",
        )
        _, d, arr = read(dst / MODEL)
        require(
            len(d["animations"]) == after
            and all(
                c["name"] == o["name"]
                and (compact or c["name"] in replacements or c == o)
                for c, o in zip(d["animations"][:before], src["animations"])
            ),
            "changed catalog",
        )
        for c in d["animations"][before:]:
            require(c["name"] in names and len(c["channels"]) == 54, "addition")
            for s in c["samplers"]:
                require(np.isfinite(arr(s["output"])).all(), "invalid track")
        room.verify(
            dst, False, json.loads((dst / manifest.name).read_bytes()), url, ENTRY
        )

    room.stage(folder, populate, confirm)
    (out / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in names])
    )
    print(
        url + ENTRY + "&gait=" + next(iter(names or replacements), "chr_idle")[4:],
        release.digest(folder / MODEL),
    )


def build():
    import motion454_break as solve

    OUT.mkdir(exist_ok=True)
    meta = json.loads(prev.META.read_bytes())
    room.verify(prev.STAGE, False, meta, prev.URL, ENTRY)
    raw, d, a = read(prev.STAGE / MODEL)
    clips = solve.solve(d, a)
    kit = solve.payload(d, a)
    require(set(clips) == {NAME} and set(kit) == {"Left"} and solve.BREAK == 8, "event")
    t, p, q = clips[NAME]
    addition = tracks({NAME: dict(time=t, hip=p, **q)})
    glb = append_glb(
        d,
        raw,
        addition,
        expected_count=201,
        study="457 new shield break from 454 observations",
    )
    group = HOOK.replace(
        "DATA457", json.dumps(kit["Left"], separators=(",", ":"))
    ).replace("BREAK457", str(solve.BREAK))
    js = hook(
        (prev.STAGE / "studio.js").read_bytes(),
        group,
        [NAME],
        "drop457",
        "shield457",
        "break457",
    )
    js = js.replace("452 · 劍盾普通斬擊".encode(), "457 · 盾破".encode())
    assemble(prev, STAGE, OUT, META, PORT, meta, glb, js, [NAME])
    shutil.copyfile(solve.OUT / "kinematics.json", OUT / "kinematics.json")


def detail(js):
    return js.replace(
        "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
        "0,4,7,8,9,12,18,24,n-1",
    ).replace(
        "frames.push({clock,",
        """const obj=v.shield457;
    const model=v.clone.matrixWorld.clone().invert().multiply(obj.matrixWorld).toArray();
    frames.push({shield:model,visible:obj.visible,clock,""",
    )


def check():
    q = json.loads((OUT / "kinematics.json").read_bytes())
    frames = json.loads((OUT / "views" / (NAME + ".json")).read_bytes())["frames"]
    m = np.array([r["shield"] for r in frames]).reshape(-1, 4, 4).transpose(0, 2, 1)
    require(np.allclose(m, q["props"]["Left"][:-1], atol=1e-5), "shield drift")
    require(
        [f["visible"] for f in frames]
        == q["visible"]["Left"][:-1]
        == [j < 8 for j in range(len(m))],
        "shield visibility",
    )
    print(len(frames), "verified frames, removed from frame 8")


if __name__ == "__main__":
    if "--serve" in sys.argv or "--live" in sys.argv:
        m = json.loads(META.read_bytes())
        room.verify(STAGE, "--live" in sys.argv, m, URL, ENTRY)
        if "--serve" in sys.argv:
            room.serve(STAGE, m, ENTRY)
        print("Verified", URL + ENTRY)
    elif "--preview" in sys.argv:
        from motion429_preview import capture

        capture(NAME, root=OUT, stage=STAGE, manifest=META, transform=detail)
        check()
    else:
        build()
