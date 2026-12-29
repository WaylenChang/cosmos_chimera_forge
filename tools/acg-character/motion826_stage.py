"""Pack a local 826 sibling of the pinned 825B two-handed sweeps."""

import os

os.environ["ROOM825"] = "825b"
import motion825_stage as base
from motion824_stage import c, m, read, write, control, ENTRY, digest, HERE, patch
from motion825_arc import sweeps
from motion826_arc import sweep
from motion826_scan import inspect
from pathlib import Path
import socket
import tempfile
import struct
import subprocess
import sys
import gc

TAG = os.getenv("ROOM826", "826c")
PORT = {f"826{x}": 19732 + i for i, x in enumerate("abcdef")}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = base.STAGE.with_name("motion" + TAG)
META = STAGE / "826.json"
HOME = base.HOME.with_name("motion826")
OUT = HOME / TAG
PLAYER = "c9eda2693b8907adbcbe8045394189f74265f6e57c31774b6faccad5d9446736"
MODEL = "de6ef174dbd0f9fd1b36ad8ed42b34b89d0e10b52ee731ed802692744786357b"


def gates(k, row, info):
    assert -0.01 <= row["drop"] and 0.4 < row["land"] < 1 and row["raiseMM"] > 100, (
        k,
        row,
    )
    assert row["pole"] <= 0 and row["rev"] == 0 and row["speed"] > 0, (k, row)
    assert (
        row["frame"] < 45
        and row["delta"] < 25
        and row["native"] < 20
        and row["shaftStep"] < 15
    ), (k, row)
    if info["held"] not in ("staff", "banner"):
        assert row["impact"] < 2 and row["deviation"] < 5, (k, row)
    if info["start"] == -30 and info["right"]:
        assert row["corner"] < 12, (k, row)
    if info["right"]:
        assert abs(row["twist"] + 360) < 0.01 and row["back"] < -0.5, (k, row)


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    changed = {}
    for k in sweeps(s):
        q, path, info, _ = sweep(s, k)
        row = {n: float(value) for n, value in inspect(s, k, q, path, info).items()}
        gates(k, row, info)
        edited = base.base.base.append(s, k, q, binary)
        assert "Spine" in edited and ("Hips" in edited) == info["right"]
        changed[k] = dict(plan=info, channels=edited, fit=row)
        s.track(k)["pose"] = path
        s.edits[k] = True
    write(OUT / "changes.json", changed)
    print("Packed motion", len(changed), flush=True)
    with patch.object(c, "connect", lambda js: js):
        js = s.player()
    s.groups.clear()
    gc.collect()
    title = "825B · 雨森 雙手橫掃"
    assert js.count(title) == 2
    return js.replace(title, TAG.upper() + " · 雨森 迴身橫掃"), c.prune(
        m.encode(s.d, binary), OUT / "prune.json", count=len(s.clips)
    )


def build():
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    pins = read(base.META)
    assert pins["inputs"]["studio.js"] == PLAYER and pins["inputs"][m.MODEL] == MODEL
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "baseline.json", pins)
    write(
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion826_*.py")}
    )
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for name, h in (pins["inputs"] | pins["generated"]).items():
            src = base.STAGE / name
            assert digest(src) == h, name
            (dest / name).hardlink_to(src)
        m.room.verify(dest, False, pins, base.URL, ENTRY)
        js, glb = bake(c.Study(dest))
        runner = base.base.base.base.base.src.once(
            (dest / "verify.cjs").read_text("utf8"), base.URL + "/", URL + "/"
        )
        for name, data in [
            ("studio.js", js.encode()),
            ("verify.cjs", runner.encode()),
            (m.MODEL, glb),
        ]:
            fresh = dest / ("new-" + name)
            fresh.write_bytes(data)
            if name.endswith("js"):
                subprocess.run(["node", "--check", fresh], check=True)
            fresh.replace(dest / name)
            pins["inputs"][name] = digest(dest / name)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"][m.MODEL], flush=True)


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(base.META)
    m.room.verify(base.STAGE, False, read(base.META), base.URL, ENTRY)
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
