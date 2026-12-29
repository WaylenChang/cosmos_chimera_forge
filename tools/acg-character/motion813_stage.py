"""Immutable Amemori 813 timing and motion rooms, derived directly from 812F."""

import sys
import os
import tempfile
import socket
import subprocess
from pathlib import Path
from unittest.mock import patch

os.environ["ROOM812"] = "812f"
import motion812_stage as parent
from motion812_stage import read, write, digest, once, control, m, ENTRY
from motion813_kernel import patch_grid, GRID

TAG = os.environ.get("ROOM813", "813b")
PORT = {
    "813p": 19651,
    "813q": 19652,
    "813r": 19653,
    "813": 19654,
    "813b": 19655,
    "813c": 19656,
    "813d": 19657,
}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = parent.STAGE.with_name("motion" + TAG)
HOME = parent.HOME.with_name("motion813")
OUT = HOME / TAG
META = STAGE / "813.json"
PROBE = TAG in ("813p", "813q", "813r")


def build():
    pins = read(parent.META)
    assert pins["inputs"][m.MODEL].startswith("773f7cc1")
    assert pins["inputs"]["studio.js"].startswith("b5fd3cab")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            origin = parent.STAGE / k
            assert digest(origin) == h, k
            (dest / k).hardlink_to(origin)
        m.room.verify(dest, False, pins, parent.URL, ENTRY)
        write(OUT / "baseline.json", pins)
        js = (dest / "studio.js").read_text("utf8")
        ui = (dest / "room.js").read_text("utf8")
        js = patch_grid(js)
        if not PROBE:
            from motion813_pack import assemble
            from motion813_stop import stop

            js, ui = assemble(js, ui, dest / ("new-" + m.MODEL), HOME, OUT, TAG)
            js = stop(js)
            (dest / ("new-" + m.MODEL)).replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
        if TAG != "813p":
            from motion813_perf import optimize

            js, ui = optimize(js, ui, TAG)
        js = js.replace("812F · 雨森 持武與重心", TAG.upper() + " · 雨森 持武與重心")
        runner = once(
            (dest / "verify.cjs").read_text("utf8"), parent.URL + "/", URL + "/"
        )
        for key, value in [("studio.js", js), ("room.js", ui), ("verify.cjs", runner)]:
            fresh = dest / ("new-" + key)
            fresh.write_bytes(value.encode())
            subprocess.run(["node", "--check", fresh], check=True)
            fresh.replace(dest / key)
            pins["generated" if key == "room.js" else "inputs"][key] = digest(
                dest / key
            )
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        write(OUT / "grid.json", dict(sha256=digest(GRID)))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(parent.META)
    assert read(OUT / "grid.json")["sha256"] == digest(GRID)
    m.room.verify(parent.STAGE, False, read(parent.META), parent.URL, ENTRY)
    print("Verified", TAG, URL)


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
