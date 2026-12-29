"""Pack a local 825 sibling of the pinned 824G two-handed sweeps."""

import os

os.environ["ROOM824"] = "824g"
import motion824_stage as base
from motion824_stage import c, m, read, write, control, ENTRY, digest, HERE, patch
from motion825_arc import sweep, sweeps
from motion825_testbed import measure
from pathlib import Path
import socket
import tempfile
import struct
import subprocess
import sys
import gc

TAG = os.getenv("ROOM825", "825b")
PORT = {f"825{x}": 19725 + i for i, x in enumerate("abcdef")}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = base.STAGE.with_name("motion" + TAG)
META = STAGE / "825.json"
HOME = base.HOME.with_name("motion825")
OUT = HOME / TAG
PLAYER = "4c94131c59a9ba7f429ad4029fdbbc4d0ff3ec125f60fb3194775a04d21573be"
MODEL = "8675a794341a1af7c734155741b1950689eb962ed8082357dea98c74906bd9af"


def gates(k, row):
    assert (
        -0.01 <= row["floor"]
        and 0.4 < row["land"] < 1
        and 0.4 < row["hold"] < 1
        and row["lift"] > 100
    ), (k, row)
    assert (
        row["pole"] <= 0 and row["rev"] == 0 and row["end"] < 0 and row["wrist"] < 130
    ), (k, row)
    assert row["grip"] < 0.01 and row["foot"] < 0.01 and row["up"] <= 0, (k, row)
    assert row["frame"] < 45 and row["delta"] < 25 and row["native"] < 20, (k, row)
    assert row["after"] > row["before"] > 0, (k, row)
    if k.endswith(("_r", "_right")):
        assert row["turn"] > row["turn0"] + 25, (k, row)


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    changed = {}
    for k in sweeps(s):
        q, path, info = sweep(s, k, clearance=TAG != "825a")
        row = measure(s, k, q, path, info)
        gates(k, row)
        edited = base.base.append(s, k, q, binary)
        assert "Hips" in edited and "Spine" in edited
        changed[k] = dict(plan=info, channels=edited, fit=row)
        s.track(k)["pose"] = path
        s.edits[k] = True
    write(OUT / "changes.json", changed)
    print("Packed motion", len(changed), flush=True)
    with patch.object(c, "connect", lambda js: js):
        js = s.player()
    s.groups.clear()
    gc.collect()
    title = "824G · 雨森 揮擊與握姿"
    assert js.count(title) == 2
    return js.replace(title, TAG.upper() + " · 雨森 雙手橫掃"), c.prune(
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
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion825_*.py")}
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
        runner = base.base.base.base.src.once(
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
