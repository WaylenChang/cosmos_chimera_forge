"""Build an isolated guard-transfer room from the verified 819D player."""

import os

os.environ["ROOM819"] = "819d"
import motion819_stage as parent
from motion819_stage import (
    c,
    m,
    read,
    write,
    digest,
    patch,
    control,
    ENTRY,
    socket,
    Path,
    src,
    sys,
    subprocess,
    tempfile,
)

TAG = os.getenv("ROOM820", "820d")
PORT = {"820": 19691, "820b": 19692, "820c": 19693, "820d": 19694}[TAG]
STAGE = parent.STAGE.with_name("motion" + TAG)
HOME = parent.HOME.with_name("motion820")
OUT = HOME / TAG
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "820.json"
HERE = Path(__file__).resolve().parent


def pins819():
    pins = read(parent.META)
    assert (
        pins["inputs"]["studio.js"]
        == "6d920a167b56de2c2301209ef3337e70c874d20f41abba99a6fbb406933df6b3"
    )
    assert (
        pins["inputs"][m.MODEL]
        == "1dcafbbfe4c2f0b864db80993d4e7d0c39d0a9bbee0e4ebc234729ca3c4d305d"
    )
    return pins


def connect(js):
    title = "819D · 雨森 持武連招"
    assert js.count(title) == 2
    js = js.replace(title, TAG.upper() + title[4:])

    def insert(a, b):
        nonlocal js
        js = src.once(js, a, b)

    def module(name):
        return (HERE / ("motion820_" + name + ".js")).read_text("utf8")

    a, b = js.index("function lift819("), js.index("function grasp814(")
    insert(
        js[a:b],
        "\n".join(module(n) for n in ("sword", "relay", "stock", "shaft", "other"))
        + "\n",
    )
    insert(
        "  if(mix.grip&&mix.support814&&after.family==='heavy'&&defense819(before)!==defense819(after)){",
        """  const travel820=r=>r?.adventure&&['walk','run','sneak','idle','crouch'].includes(r.mode);
  const transfer820=before?.stem&&before.stem===after?.stem&&
   ((travel820(before)&&defense819(after))||(travel820(after)&&defense819(before)));
  if(transfer820){
   mix.firearm820=[609,619].includes(after.camera);
   if(after.stem==='harpoon_reel'&&hand)mix.support814=v.bones.get('LeftHand');
   if(mix.support814)mix.start820=hands820(v);
   const ticks=after.stem==='sword_2h'?13:mix.firearm820?14:after.camera===446?12:10;
   mix.span=Math.min(next.duration*.46,ticks/30);
  }
  if(mix.grip&&mix.support814&&(after.family==='heavy'||mix.firearm820)&&defense819(before)!==defense819(after)){""",
    )
    insert(
        "    mix.socket814=mix.authored.clone().multiply(mix.support814.matrixWorld);",
        """    if(mix.start820){
     mix.u820=u;
     mix.end820=hands820(v);
    }
    mix.socket814=mix.authored.clone().multiply(mix.support814.matrixWorld);""",
    )
    insert(
        " const start=Math.atan2(first.z,first.x),end=Math.atan2(last.z,last.x);",
        """ if(mix.firearm820)return stock820(v,mix,first,last,q0,q1,k,held);
 const start=Math.atan2(first.z,first.x),end=Math.atan2(last.z,last.x);""",
    )
    insert(
        " if(mix.relay819?.sword)lift819(v,mix,main,other);",
        """ if(mix.relay819?.sword)lift819(v,mix,main,other);
 else if(mix.firearm820)firearm820(v,mix,main,other);
 else if(mix.relay819)shaft820(v,mix,main,other);
 else if(mix.start820)other820(v,mix,main,other);""",
    )
    insert(
        "  for(const bone of [a,b,c])stored.push([bone,bone.quaternion.clone()]);",
        """  for(const bone of [a,b,c])stored.push([bone,bone.quaternion.clone()]);
  if(mix.start820)seed820(mix,a,b);""",
    )
    insert(
        "v.mixer.update(0);\n  if(mix.stop813",
        """if(mix.firearm820&&!mix.goal820){
   // Read the actual landing pose once. Do not advance physics or the playhead.
   const now=incoming.time;
   incoming.time=mix.span;
   v.mixer.update(0);
   mix.goal820=hands820(v);
   incoming.time=now;
  }
  v.mixer.update(0);
  if(mix.stop813""",
    )
    insert(
        "  aim814(a,s,b,elbow);\n  aim814(b,elbow,c,target);",
        """  aim814(a,s,b,elbow);
  aim814(b,elbow,c,target);
  if(mix.firearm820)roll820(mix,b,c,turn);""",
    )
    assert "function seed820(" in js
    return js


def build():
    pins = pins819()
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            original = parent.STAGE / k
            assert digest(original) == h, k
            (dest / k).hardlink_to(original)
        write(OUT / "baseline.json", pins)
        s = c.Study(dest)
        import motion820_stock
        import motion820_other

        owners = {}
        for mod in (motion820_stock, motion820_other):
            before = set(s.edits)
            mod.apply(s)
            owners[mod.__name__] = sorted(set(s.edits) - before)
            print(mod.__name__, len(owners[mod.__name__]), flush=True)
        assert all(s.menu[k]["mode"] in ("guard", "block", "parry") for k in s.edits)
        write(OUT / "owners.json", owners)
        write(OUT / "changes.json", {k: s.menu[k] for k in sorted(s.edits)})
        write(OUT / "routes.json", s.routes)
        with patch.multiple(c, TAG=TAG, OUT=OUT, connect=connect):
            new = dest / ("new-" + m.MODEL)
            new.write_bytes(s.export())
            new.replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
            for cam in list(s.groups):
                if cam != 446 and f"const props{cam}=packed815(" not in s.js:
                    assert s.groups[cam] == c.groups(s.js, cam), cam
                    del s.groups[cam]
            player = s.player()
        runner = src.once(
            (dest / "verify.cjs").read_text("utf8"), parent.URL + "/", URL + "/"
        )
        ui = src.once(
            (dest / "room.js").read_text("utf8"),
            " const presets={",
            """ const presets={
  '大劍移動格擋':'adv_sword_2h_walk def_sword_2h_guard adv_sword_2h_run def_sword_2h_block adv_sword_2h_run adv_sword_2h_sneak def_sword_2h_parry adv_sword_2h_sneak',
  '旗幟移動格擋':'adv_banner_2h_walk def_banner_2h_guard adv_banner_2h_run def_banner_2h_block adv_banner_2h_walk',
  '弓移動格擋':'adv_bow_line_walk def_bow_line_block adv_bow_line_run def_bow_line_guard adv_bow_line_sneak',
  '火炮移動格擋':'adv_cannon_2h_arc_walk def_cannon_2h_arc_block adv_cannon_2h_arc_run def_cannon_2h_arc_guard adv_cannon_2h_arc_sneak',""",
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
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == pins819()
    m.room.verify(parent.STAGE, False, pins819(), parent.URL, ENTRY)
    print("Verified", TAG, URL, flush=True)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    elif "--audit" in sys.argv:
        import motion816_audit as audit

        with patch.multiple(
            audit,
            STAGE=STAGE,
            META=META,
            OUT=OUT,
            TAG=TAG,
            Study=lambda stage=parent.STAGE: c.Study(stage),
        ):
            audit.run()
    else:
        build()
