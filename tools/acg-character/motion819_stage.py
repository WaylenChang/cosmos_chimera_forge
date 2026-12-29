"""Build and verify a private 819 room on the sealed 818C actor and mixer."""

import os

os.environ["ROOM818"] = "818c"
import motion818_stage as base
import motion816_stage as c
from motion816_stage import (
    m,
    src,
    digest,
    read,
    write,
    patch,
    control,
    ENTRY,
    socket,
    sys,
    subprocess,
    tempfile,
    Path,
)

TAG = os.environ.get("ROOM819", "819d")
PORT = {"819": 19687, "819b": 19688, "819c": 19689, "819d": 19690}[TAG]
STAGE = base.STAGE.with_name("motion" + TAG)
HOME = base.HOME.with_name("motion819")
OUT = HOME / TAG
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "819.json"


def identity():
    pins = read(base.META)
    assert pins["inputs"]["studio.js"].startswith("37c1715d934e64b9")
    assert pins["inputs"][m.MODEL].startswith("4d92f1d7286ce352")
    return pins


def connect(js):
    title = "818C · 雨森 持武連招"
    assert js.count(title) == 2
    return js.replace(title, TAG.upper() + " · 雨森 持武連招")


def relay(js):
    js = src.once(
        js,
        " function packed815(kit){",
        """ const paths819=new Map();
 function packed815(kit){
  for(const [key,track] of Object.entries(kit.tracks))paths819.set(key,track);""",
    )
    js = src.once(
        js,
        "window.armed803={resolve:variant803,menu:combat794};",
        "window.armed803={resolve:variant803,menu:combat794,paths819};",
    )
    js = src.once(
        js,
        "function grasp814(v,mix){",
        (
            (HOME / TAG / "support.js")
            if TAG in ("819b", "819c")
            else Path(__file__).with_name("motion819_support.js")
        ).read_text("utf8")
        + "\nfunction grasp814(v,mix){",
    )
    js = src.once(
        js,
        "  old.paused=true;\n  old.setEffectiveWeight(1);",
        """  const defense819=r=>['guard','block','parry'].includes(r.mode);
  if(mix.grip&&mix.support814&&after.family==='heavy'&&defense819(before)!==defense819(after)){
   mix.support814.updateWorldMatrix(true,false);
   obj.updateWorldMatrix(true,false);
   const old=obj.matrixWorld.clone().invert().multiply(mix.support814.matrixWorld);
   const pose=window.armed803.paths819.get(next.name).pose;
   mix.relay819={old,pose,enter:defense819(after),sword:after.stem==='sword_2h'};
   mix.span=Math.min(next.duration*.35,Math.max(mix.span,.34));
  }
  old.paused=true;
  old.setEffectiveWeight(1);""",
    )
    if TAG in ("819c", "819d"):
        js = src.once(
            js,
            "const arms=[other,main];",
            """if(mix.relay819?.sword)lift819(v,mix,main,other);
 const arms=[other,main];""",
        )
        js = src.once(
            js,
            "for(const {a,b,c,s,e,w,A,B,target,turn} of arms){",
            "for(const {a,b,c,s,e,w,A,B,target,turn,pole819,weight819} of arms){",
        )
        js = src.once(
            js,
            "  const elbow=s.clone().addScaledVector(dir,along).addScaledVector(pole,Math.sqrt(Math.max(0,A*A-along*along)));",
            """  if(pole819){
   pole819.addScaledVector(dir,-pole819.dot(dir)).normalize();
   pole.lerp(pole819,weight819).normalize();
  }
  const elbow=s.clone().addScaledVector(dir,along).addScaledVector(pole,Math.sqrt(Math.max(0,A*A-along*along)));""",
        )
    return src.once(
        js,
        "mix.socket814=mix.authored.clone().multiply(mix.support814.matrixWorld);",
        """mix.socket814=mix.authored.clone().multiply(mix.support814.matrixWorld);
    if(mix.relay819)relay819(v,mix,incoming,u,weight);""",
    )


def build():
    pins = identity()
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, value in (pins["inputs"] | pins["generated"]).items():
            path = base.STAGE / k
            assert digest(path) == value, k
            (dest / k).hardlink_to(path)
        m.room.verify(dest, False, pins, base.URL, ENTRY)
        write(OUT / "baseline.json", pins)
        print("Reproduced 818C in isolated sibling", flush=True)
        s = c.Study(dest)
        import motion819_sword, motion819_brace, motion819_stock

        owners = {}
        for module in (motion819_sword, motion819_brace, motion819_stock):
            before = set(s.edits)
            write(
                OUT / "progress.json",
                dict(stage=TAG, step=module.__name__, completed=list(owners)),
            )
            module.apply(s)
            for k in set(s.edits) - before:
                assert s.menu[k]["mode"] in ("guard", "block", "parry")
            owners[module.__name__] = sorted(set(s.edits) - before)
            print(module.__name__, len(owners[module.__name__]), flush=True)
        write(OUT / "owners.json", owners)
        write(OUT / "changes.json", {k: s.menu[k] for k in sorted(s.edits)})
        write(OUT / "routes.json", s.routes)
        with patch.multiple(c, TAG=TAG, OUT=OUT, connect=connect):
            new = dest / ("new-" + m.MODEL)
            new.write_bytes(s.export())
            new.replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
            # Shield mounts are static, hand-local and stored as plain JSON.
            for cam in list(s.groups):
                if cam != 446 and f"const props{cam}=packed815(" not in s.js:
                    assert s.groups[cam] == c.groups(s.js, cam), cam
                    del s.groups[cam]
            player = s.player()
            if TAG != "819":
                player = relay(player)
        runner = src.once(
            (dest / "verify.cjs").read_text("utf8"), base.URL + "/", URL + "/"
        )
        ui = src.once(
            (dest / "room.js").read_text("utf8"),
            " const presets={",
            """ const presets={
  '大劍托面格擋':'adv_sword_2h_idle def_sword_2h_guard def_sword_2h_block def_sword_2h_parry adv_sword_2h_idle',
  '重武器前移格擋':'def_axe_hammer_2h_guard def_axe_hammer_2h_block def_axe_2h_block def_spear_2h_parry def_banner_2h_guard def_staff_2h_block def_scythe_parry',
  '長槍支撐與回收':'def_sniper_2h_line_guard def_sniper_2h_line_block def_sniper_2h_line_parry def_cannon_2h_arc_guard def_marksman_2h_line_block',""",
        )
        for k, value in (
            ("studio.js", player),
            ("verify.cjs", runner),
            ("room.js", ui),
        ):
            fresh = dest / ("new-" + k)
            fresh.write_bytes(value.encode())
            subprocess.run(["node", "--check", fresh], check=True)
            fresh.replace(dest / k)
            pins["generated" if k == "room.js" else "inputs"][k] = digest(dest / k)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
        write(
            OUT / "progress.json", dict(stage=TAG, step="built", completed=list(owners))
        )
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == identity()
    m.room.verify(base.STAGE, False, identity(), base.URL, ENTRY)
    print("Verified", TAG, URL, flush=True)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
