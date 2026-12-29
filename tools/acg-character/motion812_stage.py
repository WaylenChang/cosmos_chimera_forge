"""Stage an immutable local room on the 811 controls and 810F model."""

import sys
import os
import socket
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import patch
import motion811_stage as src
from motion811_stage import read, write, digest, once, control
from motion812_perf import optimize

TAG = os.environ.get("ROOM812", "812f")
PORT = {
    "812p": 19642,
    "812q": 19643,
    "812r": 19644,
    "812": 19645,
    "812b": 19646,
    "812c": 19647,
    "812d": 19648,
    "812e": 19649,
    "812f": 19650,
}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = src.STAGE.with_name("motion" + TAG)
HOME = src.OUT.with_name("motion812")
OUT = HOME / TAG
META = STAGE / "812.json"
ENTRY = src.base.ENTRY
m = src.base.m


def build():
    pins = read(src.META)
    assert pins["inputs"][m.MODEL].startswith("1539d3a3")
    assert pins["inputs"]["studio.js"].startswith("7d6ec5ee")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            origin = src.STAGE / k
            assert digest(origin) == h, k
            (dest / k).hardlink_to(origin)
        m.room.verify(dest, False, pins, src.URL, src.ENTRY)
        write(OUT / "baseline.json", pins)
        js = (dest / "studio.js").read_text("utf8")
        ui = (dest / "room.js").read_text("utf8")
        if TAG not in ("812p", "812q"):
            from motion812_pack import assemble

            js, ui = assemble(js, ui, dest / ("new-" + m.MODEL), HOME, OUT, TAG)
            (dest / ("new-" + m.MODEL)).replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
        js = optimize(js).replace(
            "811 · 雨森 表情與社交", TAG.upper() + " · 雨森 持武與重心"
        )
        if TAG in {"812c", "812d", "812e"}:
            from motion812_cold import prepare

            js, ui = prepare(js, ui)
            if TAG in {"812d", "812e"}:
                from motion812_cold import rebind

                js = rebind(js)
                if TAG == "812e":
                    from motion812_rack import rack

                    js, ui = rack(js, ui)
        if TAG == "812f":
            from motion812_landing import land
            from motion812_rack import scroll

            js, ui = land(js), scroll(ui)
        runner = once((dest / "verify.cjs").read_text("utf8"), src.URL + "/", URL + "/")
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
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(src.META)
    m.room.verify(src.STAGE, False, read(src.META), src.URL, src.ENTRY)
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
