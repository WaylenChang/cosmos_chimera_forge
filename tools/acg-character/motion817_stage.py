"""Build and verify a private 817 room on the sealed 816C actor and mixer."""

import os

os.environ["ROOM816"] = "816c"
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

TAG = os.environ.get("ROOM817", "817e")
PORT = {"817": 19677, "817b": 19678, "817c": 19679, "817d": 19680, "817e": 19681}[TAG]
STAGE = c.STAGE.with_name("motion" + TAG)
HOME = c.HOME.with_name("motion817")
OUT = HOME / TAG
URL = f"http://127.0.0.1:{PORT}"
META = STAGE / "817.json"


def identity():
    pins = read(c.META)
    assert pins["inputs"]["studio.js"].startswith("b11173aad217743e")
    assert pins["inputs"][m.MODEL].startswith("19d3928163ccd4e0")
    return pins


def connect(js):
    title = "816C · 雨森 持武連招"
    assert js.count(title) == 2
    js = src.once(
        js,
        "   const carry=a.stem===",
        """   if((a.stem==='axe_hammer_2h'||a.stem==='axe_2h')&&!a.adventure&&a.mode!=='guard'&&a.mode!=='block'&&a.mode!=='parry')scale+=s*.82;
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
            path = c.STAGE / k
            assert digest(path) == value, k
            (dest / k).hardlink_to(path)
        m.room.verify(dest, False, pins, c.URL, ENTRY)
        write(OUT / "baseline.json", pins)
        print("Reproduced 816C in isolated sibling", flush=True)
        s = c.Study(dest)
        import motion817_heavy, motion817_banner, motion817_guards, motion817_carry

        import motion817_heavy_lift, motion817_support, motion817_stock, motion817_pistol

        owners = {}
        for module in (
            motion817_heavy,
            motion817_heavy_lift,
            motion817_support,
            motion817_banner,
            motion817_guards,
            motion817_stock,
            motion817_pistol,
            motion817_carry,
        ):
            before = set(s.edits)
            write(
                OUT / "progress.json",
                dict(stage=TAG, step=module.__name__, completed=list(owners)),
            )
            module.apply(s)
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
            (dest / "verify.cjs").read_text("utf8"), c.URL + "/", URL + "/"
        )
        ui = src.once(
            (dest / "room.js").read_text("utf8"),
            " const presets={",
            """ const presets={
  '軍旗翻滾與跳擊':'adv_banner_2h_idle adv_banner_2h_roll_right adv_banner_2h_idle atk_banner_2h_roll_right adv_banner_2h_idle atk_banner_2h_jump',
  '雙槍格擋與撥擋':'adv_ranged_arc_l_idle def_ranged_arc_l_guard def_ranged_arc_l_block def_ranged_arc_l_parry def_sniper_2h_line_block def_harpoon_reel_guard',
  '大槌握柄與回收':'adv_axe_hammer_2h_idle adv_axe_hammer_2h_walk adv_axe_hammer_2h_run atk_axe_hammer_2h_sweep_l adv_axe_hammer_2h_idle atk_axe_hammer_2h_front',
  '大斧握柄與回收':'adv_axe_2h_idle adv_axe_2h_walk adv_axe_2h_run atk_axe_2h_sweep_r adv_axe_2h_idle atk_axe_2h_front',
  '劍盾右翻與格擋':'adv_sword_shield_guard_roll_right adv_sword_shield_guard_idle def_sword_shield_guard_guard def_sword_shield_guard_block def_sword_shield_guard_parry atk_sword_shield_guard_roll_right',
  '雙手持武步態':'adv_sword_2h_idle adv_sword_2h_walk adv_sword_2h_run adv_spear_2h_run adv_banner_2h_walk adv_bow_line_walk adv_sniper_2h_line_run',""",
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
    m.room.verify(c.STAGE, False, identity(), c.URL, ENTRY)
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
