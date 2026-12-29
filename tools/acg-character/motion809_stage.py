"""Build a sibling of the verified 808B room. Never rewrite shared links."""

import os

os.environ["ROOM808"] = "808b"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import socket
import sys
import struct
import tempfile
import subprocess
from pathlib import Path
from collections import defaultdict
from unittest.mock import patch
import motion808_stage as control
import motion808b_stage as original
from motion808_stage import (
    base,
    m,
    read,
    write,
    group,
    dumps,
    channel_data,
    edit_track,
    compress,
    once,
    np,
    prune,
    digest,
    ENTRY,
)
from motion809_geo import dimensions
from motion809_legacy import legacy

TAG = os.environ.get("ROOM809", "809")
assert TAG in ("809", "809b", "809c")
PORT = {"809": 19629, "809b": 19630, "809c": 19631}[TAG]
STAGE = original.STAGE.with_name("motion" + TAG)
OUT = original.OUT.with_name("room" + TAG)
HOME = control.HOME.with_name("motion809")
META = STAGE / "809.json"
URL = f"http://127.0.0.1:{PORT}"


def sources():
    legacy(HOME)
    result = []
    for name in ["heavy", "dual", "shield", "support", "legacy"]:
        for r in read(HOME / name / "trial.json"):
            assert r["folder"] == name
            assert digest(HOME / name / r["file"]) == r["source"], r["clip"]
            result.append(r)
    assert len({r["clip"] for r in result}) == len(result)
    if TAG != "809":
        # Only the offset bow grip, chain sickle and sling require an override.
        fix = {
            r["clip"]: r
            for r in read(HOME / "supportB/trial.json")
            if r["held"] in ("bow", "sickle", "handle")
        }
        assert len(fix) == 15 and set(fix) <= set(r["clip"] for r in result)
        result = [fix.get(r["clip"], r) for r in result]
    if TAG == "809c":
        # Stable IDs and an unchanged stance on either side of the two roll repairs.
        carry = {r["clip"]: r for r in read(HOME / "rollC/trial.json")}
        report = read(HOME / "rollC/checked.json")
        assert set(carry) == {"chr_adv_sword_shield_guard_roll", "chr_adv_axe_1h_roll"}
        old = {r["clip"]: r for r in result}
        for k, row in carry.items():
            assert report[k]["control"] == old[k]["source"]
            assert report[k]["source"] == row["source"]
            assert not any(report[k]["809C"].values())
            assert all(
                old[k][t] == row[t]
                for t in old[k]
                if t not in {"file", "folder", "source"}
            )
        result = [carry.get(r["clip"], r) for r in result]
    return result


def repackage(js, dest, rows):
    raw, d, a = m.read(original.STAGE / m.MODEL)
    clips = {c["name"]: c for c in d["animations"]}
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    counts = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    buckets = defaultdict(list)
    for row in rows:
        buckets[row["camera"]].append(row)
    for tag, batch in buckets.items():
        i, j, g = group(js, tag)
        for r in batch:
            k = r["clip"]
            clip = clips[k]
            path = HOME / r["folder"] / r["file"]
            assert digest(path) == r["source"]
            q = dict(np.load(path))
            ext = dict(clip.get("extras", {}))
            oldtime = a(clip["samplers"][0]["input"]).ravel()
            assert abs(oldtime[-1] - q["time"][-1]) < 1e-5, (
                k,
                oldtime[-1],
                q["time"][-1],
            )
            assert ext.get("events30", []) == r["events"], (k, ext, r["events"])
            channel_data(q, d, binary, clip, r)
            clip["extras"] = dict(ext, study=TAG)
            t = g["tracks"][k]
            if r["family"] == "mobile":
                # Apply only the additional rigid motion of the grip pair to
                # the current mounted track. Keep the original timing and IDs.
                g["tracks"][k] = base.mount(t, q, dict(r, events=[]))
            else:
                g["tracks"][k] = edit_track(r, t, q, js)
        js = js[:i] + dumps(g) + js[j:]
        print("Group", tag, len(batch), flush=True)
    changed = [r["clip"] for r in rows]
    compress(d, binary, *counts, [clips[k] for k in changed])
    dest.write_bytes(prune(m.encode(d, binary), OUT / "prune.json", count=len(clips)))
    js, log = dimensions(js)
    write(OUT / "dimensions.json", log)
    write(OUT / "trial.json", rows)
    write(
        OUT / "plan.json",
        dict(
            revised=changed,
            total=len(clips),
            added=[],
            control=read(original.META)["inputs"],
        ),
    )
    write(OUT / "menu.json", read(original.OUT / "menu.json"))
    return js


def panel(src):
    if TAG == "809c":
        src = once(
            src,
            " const presets={",
            """ const presets={
  '持盾側翻':'adv_sword_shield_guard_roll adv_axe_1h_roll',""",
        )
    return once(
        src,
        " const presets={",
        """ const presets={
  '正前方斬擊':'atk_sword_2h_sweep atk_sword_2h_front atk_sword_2h_dash',
  '長槍踏步突刺':'atk_spear_2h_front atk_spear_2h_dash atk_spear_2h_sweep',
  '雙持舞空輪斬':'atk_melee_sweep_r atk_dual_flurry atk_dash_l',
  '盾前弓步斬':'atk_sword_shield_guard_sweep atk_sword_shield_guard_dash atk_sword_shield_guard_front',
  '胸前格擋':'def_sword_2h_guard def_sword_2h_block def_sword_2h_parry',
  '遠程架防':'def_bow_line_block def_ranged_line_block def_revolver_1h_line_parry',""",
    )


def build(check=False):
    original.verify()
    pins = read(original.META)
    assert pins["inputs"]["studio.js"].startswith("9aee373e") and pins["inputs"][
        m.MODEL
    ].startswith("c6dcc77e")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(exist_ok=True)
    rows = sources()
    print("Building", len(rows), flush=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as folder:
        dest = Path(folder) / STAGE.name
        dest.mkdir()
        js = repackage(
            (original.STAGE / "studio.js").read_text("utf8"), dest / m.MODEL, rows
        )
        js = js.replace(
            "808B · 雨森 武器攻防", TAG.upper() + " · 雨森 武器攻防"
        ).replace("雨森 808B 武器動作", "雨森 " + TAG.upper() + " 武器動作")
        assert TAG.upper() + " · 雨森 武器攻防" in js
        for k, h in (pins["inputs"] | pins["generated"]).items():
            source = original.STAGE / k
            slot = dest / k
            assert digest(source) == h
            if k in ("studio.js", "verify.cjs", "room.js"):
                if k == "studio.js":
                    text = js
                elif k == "room.js":
                    text = panel(source.read_text("utf8"))
                else:
                    text = once(
                        source.read_text("utf8"), "127.0.0.1:19625", f"127.0.0.1:{PORT}"
                    )
                slot.write_bytes(text.encode())
                subprocess.run(["node", "--check", str(slot)], check=True)
            elif not slot.exists():
                slot.hardlink_to(source)
            pins["inputs" if k in pins["inputs"] else "generated"][k] = digest(slot)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        if not check:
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
        build("--check" in sys.argv)
