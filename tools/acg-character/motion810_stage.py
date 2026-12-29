"""Stage a sealed sibling with 809C poses as the only runtime input."""

import os

os.environ["ROOM809"] = "809c"
import socket
import sys
import subprocess
import tempfile
from unittest.mock import patch
import motion809_stage as src
from motion809_stage import m, read, write, once, digest, ENTRY, control
from motion810_perf import optimize, controls

TAG = os.environ.get("ROOM810", "810")
PORT = {
    "810p": 19632,
    "810": 19633,
    "810q": 19634,
    "810b": 19635,
    "810c": 19636,
    "810r": 19637,
    "810d": 19638,
    "810f": 19640,
}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = src.STAGE.with_name("motion" + TAG)
HOME = src.HOME.with_name("motion810")
OUT = src.OUT.with_name("room" + TAG)
META = STAGE / "810.json"


def sources():
    if TAG in ("810d", "810f"):
        # Keep the measured grip corrections and slap sources immutable.
        rows = read(OUT.with_name("room810") / "trial.json")
        folder = "guard_e" if TAG == "810f" else "guard"
        edits = {r["clip"]: r for r in read(HOME / folder / "trial.json")}
        assert len(edits) == 4 and edits.keys() <= {
            r["clip"] for r in rows if r["folder"] == "blades"
        }
        return [edits.get(r["clip"], r) for r in rows]
    rows = []
    for family in ("travel", "heavy", "blades", "wheel"):
        for r in read(HOME / family / "trial.json"):
            assert (
                r["folder"] == family
                and digest(HOME / family / r["file"]) == r["source"]
            )
            rows.append(r)
    assert len(set(r["clip"] for r in rows)) == len(rows)
    slap = {r["clip"]: r for r in read(HOME / "slap/trial.json")}
    assert len(slap) == 4 and set(slap) <= {
        r["clip"] for r in rows if r["folder"] == "heavy"
    }
    rows = [slap.get(r["clip"], r) for r in rows]
    from motion810_grips import overlay

    return overlay(rows)


def build():
    src.verify()
    pins = read(src.META)
    assert pins["inputs"]["studio.js"].startswith("303c084a")
    assert pins["inputs"][m.MODEL].startswith("90488b25")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as temp:
        from pathlib import Path

        dest = Path(temp) / STAGE.name
        dest.mkdir()
        js = (src.STAGE / "studio.js").read_text("utf8")
        follow = TAG in ("810b", "810c")
        if follow:
            # Every subsequent player-only trial uses the sealed 810 export.
            baseline = STAGE.with_name("motion810")
            proof = OUT.with_name("room810")
            manifest = read(baseline / "810.json")
            assert read(proof / "verified.json")["inputs"] == manifest["inputs"]
            for key in ("studio.js", m.MODEL):
                assert digest(baseline / key) == manifest["inputs"][key]
            (dest / m.MODEL).hardlink_to(baseline / m.MODEL)
            js = (baseline / "studio.js").read_text("utf8")
            for name in ("trial", "menu", "plan", "dimensions"):
                write(OUT / (name + ".json"), read(proof / (name + ".json")))
        elif TAG in ("810p", "810q", "810r"):
            write(
                OUT / "plan.json",
                dict(revised=[], total=773, added=[], control=pins["inputs"]),
            )
        else:
            # The 809C player already has the final weapon meshes. Do not
            # reapply 809's one-time size increase when replacing motion tracks.
            rows = sources()
            from types import SimpleNamespace
            from motion810_grips import edit_track, channel_data

            parent = SimpleNamespace(STAGE=src.STAGE, OUT=src.OUT, META=src.META)
            with patch.multiple(
                src,
                original=parent,
                edit_track=edit_track,
                channel_data=channel_data,
                OUT=OUT,
                HOME=HOME,
                TAG=TAG,
                dimensions=lambda text: (text, read(parent.OUT / "dimensions.json")),
            ):
                js = src.repackage(js, dest / m.MODEL, rows)
            write(OUT / "menu.json", read(src.OUT / "menu.json"))
        from motion810_perf import switch_player, switch_controls

        if follow:
            js = (
                switch_player(js)
                .replace("810 · 雨森 武器攻防", TAG.upper() + " · 雨森 武器攻防")
                .replace("雨森 810 武器動作", "雨森 " + TAG.upper() + " 武器動作")
            )
        js = (
            js
            if follow
            else (
                optimize(js)
                .replace("809C · 雨森 武器攻防", TAG.upper() + " · 雨森 武器攻防")
                .replace("雨森 809C 武器動作", "雨森 " + TAG.upper() + " 武器動作")
            )
        )
        if TAG in ("810c", "810d", "810f"):
            from motion810_perf import cadence, cadence_controls, pacing

            if TAG in ("810d", "810f"):
                js = switch_player(js)
            js = cadence(js)
            if TAG in ("810d", "810f"):
                js = pacing(js)
                if TAG == "810f":
                    from motion810_perf import equipment

                    js = equipment(js)
        for k, sha in (pins["inputs"] | pins["generated"]).items():
            source = src.STAGE / k
            slot = dest / k
            assert digest(source) == sha
            if k in ("studio.js", "verify.cjs", "room.js"):
                if k == "studio.js":
                    code = js
                elif k == "verify.cjs":
                    code = once(
                        source.read_text("utf8"), "127.0.0.1:19631", f"127.0.0.1:{PORT}"
                    )
                else:
                    code = once(
                        controls(source.read_text("utf8")),
                        " const presets={",
                        """ const presets={
  '縱劈與馬步':'atk_sword_2h_front atk_axe_hammer_2h_front atk_axe_2h_front',
  '持武步伐':'adv_sword_2h_walk adv_sword_2h_run adv_axe_hammer_2h_run adv_axe_2h_run adv_spear_2h_run',
  '格擋中線':'def_sword_2h_block def_dual_block def_sword_1h_block def_spear_2h_block',
  '輪斬與收勢':'atk_dual_flurry atk_melee_sweep_r atk_melee_sweep_l',""",
                    )
                if (follow or TAG in ("810d", "810f")) and k == "room.js":
                    code = switch_controls(code)
                    if TAG in ("810c", "810d", "810f"):
                        code = cadence_controls(code)
                slot.write_bytes(code.encode())
                subprocess.run(["node", "--check", str(slot)], check=True)
            elif not slot.exists():
                slot.hardlink_to(source)
            pins["inputs" if k in pins["inputs"] else "generated"][k] = digest(slot)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control, STAGE=STAGE, OUT=OUT, URL=URL, META=META, TAG=TAG):
        control.verify()


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control, STAGE=STAGE, URL=URL, META=META):
            control.serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
