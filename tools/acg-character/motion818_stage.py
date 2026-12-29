"""Build and verify a private 818 room on the sealed 817E actor and mixer."""

import os

os.environ["ROOM817"] = "817e"
import motion817_stage as base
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

TAG = os.environ.get("ROOM818", "818c")
PORT = {"818": 19682, "818b": 19683, "818c": 19684, "818d": 19685, "818e": 19686}[TAG]
STAGE = base.STAGE.with_name("motion" + TAG)
HOME = base.HOME.with_name("motion818")
OUT = HOME / TAG
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "818.json"


def identity():
    pins = read(base.META)
    assert pins["inputs"]["studio.js"].startswith("24882c9a0baed4ea")
    assert pins["inputs"][m.MODEL].startswith("1c600a69e6348fe7")
    return pins


def connect(js):
    title = "817E · 雨森 持武連招"
    assert js.count(title) == 2
    js = src.once(
        js,
        "   const carry=a.stem===",
        """   if(a.stem==='sword_2h'&&a.adventure&&['run','walk','sneak'].includes(a.mode))scale+=s*.67;
   const carry=a.stem===""",
    )
    return js.replace(title, TAG.upper() + " · 雨森 持武連招")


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
        print("Reproduced 817E in isolated sibling", flush=True)
        s = c.Study(dest)
        import motion818_heavy, motion818_carry, motion818_guards, motion818_brace

        import motion818_sword

        owners = {}
        for module in (
            motion818_heavy,
            # Read walking palms and their world props on the same source frame.
            motion818_guards,
            motion818_carry,
            motion818_brace,
            motion818_sword,
        ):
            before = set(s.edits)
            write(
                OUT / "progress.json",
                dict(stage=TAG, step=module.__name__, completed=list(owners)),
            )
            result = module.apply(s)
            if module is motion818_guards:
                write(OUT / "defense.json", result)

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
        runner = src.once(
            (dest / "verify.cjs").read_text("utf8"), base.URL + "/", URL + "/"
        )
        ui = src.once(
            (dest / "room.js").read_text("utf8"),
            " const presets={",
            """ const presets={
  '大劍拖地與起劍':'adv_sword_2h_walk adv_sword_2h_run atk_sword_2h_dash adv_sword_2h_sneak atk_sword_2h_sneak_rise',
  '大槌拖行與重擊':'adv_axe_hammer_2h_idle adv_axe_hammer_2h_walk adv_axe_hammer_2h_run adv_axe_hammer_2h_idle atk_axe_hammer_2h_sweep_l adv_axe_hammer_2h_idle atk_axe_hammer_2h_front',
  '大斧拖行與重擊':'adv_axe_2h_idle adv_axe_2h_walk adv_axe_2h_run adv_axe_2h_idle atk_axe_2h_sweep_r adv_axe_2h_idle atk_axe_2h_front',
  '短劍與徒手衝刺':'adv_unarmed_run adv_dagger_wand_1h_run adv_unarmed_run adv_dagger_wand_1h_run',
  '雙手胸前防禦':'def_sword_2h_guard def_sword_2h_block def_spear_2h_parry def_axe_hammer_2h_guard def_axe_hammer_2h_block def_axe_2h_block def_banner_2h_parry',
  '單手與遠程防禦':'def_sword_1h_block def_dual_parry def_dagger_wand_1h_block def_bow_line_parry def_sniper_2h_line_block def_ranged_arc_l_block',""",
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
