"""Pack a local 827 sibling of the pinned 826C two-handed sweeps."""

import os

os.environ["ROOM826"] = "826c"
import motion826_stage as base
from motion824_stage import c, m, read, write, control, ENTRY, digest, HERE, patch
from motion825_arc import sweeps
from motion827_drive import sweep
from motion827_scan import inspect, gates
from pathlib import Path
import socket
import tempfile
import struct
import subprocess
import sys
import gc

TAG = os.getenv("ROOM827", "827b")
PORT = {f"827{x}": 19735 + i for i, x in enumerate("abcdef")}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = base.STAGE.with_name("motion" + TAG)
META = STAGE / "827.json"
HOME = base.HOME.with_name("motion827")
OUT = HOME / TAG
PLAYER = "01b2417c103dacd583b56830b0a868d538f2ecbfef48e205b89a0eda9f28439d"
MODEL = "d508f2056f2e7ed500089348209f951e131effd01bfd190b97099f1f814a3ef4"


def append_hip(s, k, q, binary):
    """Bake the forward weight transfer into the hip translation only."""
    import numpy as np

    clip = s.clips[k]
    channels = [
        h
        for h in clip["channels"]
        if h["target"]["path"] == "translation"
        and s.d["nodes"][h["target"]["node"]]["name"] == "Hips"
    ]
    (h,) = channels
    u = clip["samplers"][h["sampler"]]
    v = np.ascontiguousarray(q["hip"], dtype="<f4")
    assert v.shape == s.a(u["output"]).shape
    view = len(s.d["bufferViews"])
    s.d["bufferViews"].append(
        dict(buffer=0, byteOffset=len(binary), byteLength=v.nbytes)
    )
    binary.extend(v.tobytes())
    u["output"] = len(s.d["accessors"])
    s.d["accessors"].append(
        dict(bufferView=view, componentType=5126, type="VEC3", count=len(v))
    )


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    changed = {}
    for k in sweeps(s):
        q, path, info, _ = sweep(s, k)
        row = {n: float(value) for n, value in inspect(s, k, q, path, info).items()}
        gates(k, row, info)
        edited = base.base.base.base.append(s, k, q, binary)
        assert "Spine" in edited and "Hips" in edited
        append_hip(s, k, q, binary)
        edited.append("hip")
        changed[k] = dict(plan=info, channels=edited, fit=row)
        s.track(k)["pose"] = path
        s.edits[k] = True
    write(OUT / "changes.json", changed)
    print("Packed motion", len(changed), flush=True)
    with patch.object(c, "connect", lambda js: js):
        js = s.player()
    s.groups.clear()
    gc.collect()
    title = "826C · 雨森 迴身橫掃"
    assert js.count(title) == 2
    return js.replace(title, TAG.upper() + " · 雨森 弓步橫掃"), c.prune(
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
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion827_*.py")}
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
        runner = base.base.base.base.base.base.src.once(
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
