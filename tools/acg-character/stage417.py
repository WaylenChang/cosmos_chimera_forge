"""Build the 417 motion study from the verified 416 serving pair."""

import json
import shutil
import sys
from pathlib import Path

import stage416 as base
from stage416 import release

HERE = Path(__file__).resolve().parent
ARCHIVE = base.ROOM.with_name("motion417")
ROOM = base.ROOM.with_name("motion417b")
PORT = 19229
URL = f"http://127.0.0.1:{PORT}"
ROUTES = HERE.parents[1] / "Art/_incoming/release-room/routes"
SPEC = HERE.parents[1] / "Data/character-anims/character-anims.json"
PIN = "886a7b90aec707599fdd2b13977876f9a5ec607c70f950e61728f3c15f310563"


def catalog():
    clips = {}
    for group in json.loads(SPEC.read_bytes()):
        for c in group["clips"]:
            key = "chr_" + c["action_id"]
            row = [c[k] for k in ("frames", "loop", "events", "description")]
            release.require(clips.setdefault(key, row) == row, key)
    release.require(len(clips) == 151, "Game catalog")
    return clips


def rebuild():
    base.check(live=True)
    manifest, writes = base.inputs()
    release.require(manifest["inputs"]["studio.js"] == PIN, "416 player")

    def build(dest):
        for name in manifest["inputs"]:
            if name in writes:
                (dest / name).write_bytes(writes[name])
            else:
                shutil.copyfile(base.ROOM / name, dest / name)
        (dest / "stage.json").write_text(json.dumps(dict(port=base.PORT)))
        base.check(dest)
        (dest / "control.json").write_text(json.dumps(manifest, indent=2))

    release.amemori_room.stage(ROOM, build, lambda dest=ROOM: base.check(dest))


def generate():
    import base64
    import re

    manifest = json.loads((ROOM / "control.json").read_bytes())
    src = (base.ROOM / "studio.js").read_text(encoding="utf8")
    release.require(release.digest(base.ROOM / "studio.js") == PIN, "416 changed")
    route = (ROUTES / "rig.js").read_text(encoding="utf8")
    sizes = re.search(r"const specs=(.*?);", route, re.S)[1]
    hands = (ROUTES / "handles/amemori_sumiha.json").read_text()
    assets = json.loads((ROUTES / "sources.json").read_bytes())["assets"]
    media = {}
    for key in (
        "Sword Shield Greatsword Axe Dagger Wand Spear MagicStaff Scythe WarBanner "
        "Boomerang Pickaxe FishingRod ForgeHammer ForgeTongs ForageSickle Ladle CookingPot"
    ).split():
        path = ROUTES / "media" / (key + ".glb")
        release.require(release.digest(path) == assets[key]["sha256"], key)
        media[key] = base64.b64encode(path.read_bytes()).decode()
    ext = (HERE / "gear417.js").read_text(encoding="utf8")
    events = {k[4:]: v[2][0]["frame"] for k, v in catalog().items() if v[2]}
    ext = ext.replace("EVENTS417", json.dumps(events)).replace(
        "MEDIA417", json.dumps(media)
    )
    ext = (
        " const placement417="
        + json.dumps({k: events[k] for k in ("trap_place", "field_deploy")})
        + ";\n"
        + ext
    )
    ext = ext.replace("SIZES417", sizes).replace("HANDS417", hands)
    for anchor, replacement in [
        (
            "const t=rawTime(view,elapsed);",
            "if(asset?.model.userData.rainProfile==='amemori_sumiha')alignRoll417(view.clip);const t=rawTime(view,elapsed);",
        ),
        (
            "if(!Number.isFinite(f.release)){gripAmount(view,1);",
            """if(asset.model.userData.rainProfile==='amemori_sumiha'&&prop.value==='auto'){
   const place={chr_trap_place:'FieldTrap',chr_field_deploy:'FieldBeacon'};
   if(place[view.clip?.name]===obj.name){
    f.place=true;f.release=placement417[view.clip.name.slice(4)]/30;
   }
  }
  if(!Number.isFinite(f.release)){gripAmount(view,1);""",
        ),
        (
            "obj.position.addScaledVector(f.velocity,age);",
            """if(f.place){
   obj.visible=true;
   if(f.bottom===undefined){
    obj.updateMatrixWorld(true);
    f.bottom=new THREE.Box3().setFromObject(obj).min.y;
   }
   obj.position.y-=Math.min(Math.max(0,f.bottom),4.905*age*age);
   return;
  }
  obj.position.addScaledVector(f.velocity,age);""",
        ),
        (
            "tools.find(t=>t.mapped_clips.includes(clip))",
            "tools.find(t=>clip==='chr_revive_ally'&&asset.model.userData.rainProfile==='amemori_sumiha'?t.tool_id==='ReviveBrazier':t.mapped_clips.includes(clip))",
        ),
        (
            "yaw=0;pitch=0;zoom=1.04;\n  }\n }\n function play(){",
            "yaw=0;pitch=0;zoom=/staff|fish|spear|2h|banner|ranged|scythe|axe/.test(startup)?.62:1.04;\n  }\n }\n function play(){",
        ),
        ("416 · 動態布料", "417B · 動作與裝備"),
        (" const rawTime=clipTime;", " const rawTime=clipTime;\n" + ext),
        ("separateReach(v,save)}", "separateReach(v,save);gearPose417(v,t,save)}"),
        (
            "const item=prop.value==='auto'?tools.find",
            "const item=prop.value==='auto'?view.gear417?null:tools.find",
        ),
        (
            "if(view===views[0]&&!active)message.textContent='';",
            "if(view===views[0]&&!active)message.textContent=view.gear417?.label||'';",
        ),
        (
            "if(!active)return;\n  const socket=",
            "if(!active){if(view===views[0])message.textContent=view.gear417?.label||'';return}\n  const socket=",
        ),
        (
            "if(climbStart||['idle','walk','run'].includes(startup)){",
            "if(climbStart||['idle','walk','run'].includes(startup)||[...asset.actualClips.values()].some(c=>c.name==='chr_'+startup)){",
        ),
        (
            "const initial=climbStart?",
            "const initial=!['idle','walk','run'].includes(startup)?",
        ),
    ]:
        release.require(src.count(anchor) == 1, anchor)
        src = src.replace(anchor, replacement)
    writes = {
        "studio.js": src.encode(),
        "verify.cjs": (base.ROOM / "verify.cjs")
        .read_bytes()
        .replace(b":19226/", b":19229/"),
    }
    for k, v in writes.items():
        manifest["inputs"][k] = release.sha256(v).hexdigest()
    return manifest, writes


def stage():
    manifest, writes = generate()
    control = json.loads((ROOM / "control.json").read_bytes())
    old = (
        json.loads((ROOM / "417.json").read_bytes())
        if (ROOM / "417.json").exists()
        else control
    )
    release.amemori_room.verify(ROOM, False, old, URL, release.ENTRY)
    for name, data in writes.items():
        tmp = ROOM / (name + ".pending")
        tmp.write_bytes(data)
        tmp.replace(ROOM / name)
    (ROOM / "stage.json").write_text(json.dumps(dict(port=PORT)))
    (ROOM / "417.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    if "--rebuild" in sys.argv:
        rebuild()
    elif "--stage" in sys.argv:
        stage()
    else:
        m, _ = generate()
        release.amemori_room.verify(
            ROOM, "--serve" not in sys.argv, m, URL, release.ENTRY
        )
        print("417", URL, m["inputs"]["studio.js"], flush=True)
        if "--serve" in sys.argv:
            release.amemori_room.serve(ROOM, m, release.ENTRY)
