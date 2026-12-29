"""Build a private 813B sibling and pin the served controls, player and model."""

import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

os.environ["ROOM813"] = "813b"
import motion813_stage as src
from motion813_stage import control, m, read, write, digest, once, ENTRY
from motion814_perf import optimize

TAG = os.environ.get("ROOM814", "814")
PORT = {
    "814p": 19658,
    "814q": 19659,
    "814": 19660,
    "814b": 19661,
    "814c": 19662,
    "814d": 19663,
    "814e": 19664,
    "814f": 19665,
}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = src.STAGE.with_name("motion" + TAG)
HOME = src.HOME.with_name("motion814")
OUT = HOME / TAG
META = STAGE / "814.json"


def build():
    pins = read(src.META)
    assert pins["inputs"]["studio.js"].startswith("4d2c6929")
    assert pins["inputs"][m.MODEL].startswith("509e232e")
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
        m.room.verify(dest, False, pins, src.URL, ENTRY)
        write(OUT / "baseline.json", pins)
        js = (dest / "studio.js").read_text("utf8")
        ui = (dest / "room.js").read_text("utf8")
        if TAG not in {"814p", "814q"}:
            from motion814_pack import assemble

            js, ui = assemble(js, ui, dest / ("new-" + m.MODEL), HOME, OUT, TAG)
            (dest / ("new-" + m.MODEL)).replace(dest / m.MODEL)
            pins["inputs"][m.MODEL] = digest(dest / m.MODEL)
        js = optimize(js, TAG)
        if TAG == "814c":
            from motion814_ready import changes

            js, ui = changes(js, ui)
        if TAG == "814d":
            from motion814_ready import frame

            js = frame(js)
        js = js.replace("813B · 雨森 持武與重心", TAG.upper() + " · 雨森 持武與重心")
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
    m.room.verify(src.STAGE, False, read(src.META), src.URL, ENTRY)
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
