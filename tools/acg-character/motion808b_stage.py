"""808B reuses the accepted export checks of the 808 study, with an isolated player."""

import os
import sys
from unittest.mock import patch
import subprocess
import socket
import tempfile
from pathlib import Path
import motion808_stage as control
from motion808_stage import read, write, m, once, digest, ENTRY
from motion808_transport import transport

TAG = os.environ.get("ROOM808", "808b")
assert TAG in ("808b", "808c", "808d", "808e")
STAGE = control.STAGE.with_name("motion" + TAG)
OUT = control.OUT.with_name("room" + TAG)
META = STAGE / "808.json"
PORT = {"808b": 19625, "808c": 19626, "808d": 19627, "808e": 19628}[TAG]
URL = f"http://127.0.0.1:{PORT}"


def align(js):
    # A completed ticket can be consumed at any time. Only draw during a
    # browser animation callback, never between two compositor opportunities.
    js = once(
        js, "let waiting806=null,presentedBetween806=false;", "let waiting806=null;"
    )
    js = once(
        js,
        "||focus==='reference'||presentedBetween806)return;",
        "||focus==='reference')return;",
    )
    js = once(js, "   paint806(v);presentedBetween806=true;", "   commit799();")
    js = once(
        js, "  const delivered=presentedBetween806;\n  presentedBetween806=false;\n", ""
    )
    js = once(js, "  if(!delivered)paint806(v);", "  paint806(v);")
    return once(
        js,
        "   renderer.render(v.scene,v.camera);\n   stats.paints++;",
        "   renderer.render(v.scene,v.camera);\n   renderer.getContext().flush();\n   stats.paints++;",
    )


def build():
    control.verify()
    pins = read(control.META)
    checks = read(control.OUT / "verified.json")
    assert checks["inputs"] == pins["inputs"] and pins["inputs"][
        "studio.js"
    ].startswith("a548c663")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as folder:
        dest = Path(folder) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            src = control.STAGE / k
            dst = dest / k
            assert digest(src) == h
            if k in ("studio.js", "verify.cjs"):
                js = src.read_text("utf8")
                if k == "studio.js":
                    js = (
                        transport(js)
                        .replace("808 · 雨森 武器攻防", "808B · 雨森 武器攻防")
                        .replace("雨森 808 武器動作", "雨森 808B 武器動作")
                    )
                    if TAG in ("808d", "808e"):
                        from motion808_swept import swept

                        js = (
                            swept(js, extended=TAG == "808e")
                            .replace(
                                "808B · 雨森 武器攻防", TAG.upper() + " · 雨森 武器攻防"
                            )
                            .replace(
                                "雨森 808B 武器動作",
                                "雨森 " + TAG.upper() + " 武器動作",
                            )
                        )
                    if TAG == "808c":
                        js = (
                            align(js)
                            .replace("808B · 雨森 武器攻防", "808C · 雨森 武器攻防")
                            .replace("雨森 808B 武器動作", "雨森 808C 武器動作")
                        )
                else:
                    js = once(js, "127.0.0.1:19623", f"127.0.0.1:{PORT}")
                dst.write_bytes(js.encode())
                subprocess.run(["node", "--check", str(dst)], check=True)
                pins["inputs"][k] = digest(dst)
            else:
                dst.hardlink_to(src)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    for name in ["trial.json", "plan.json", "menu.json"]:
        (OUT / name).write_bytes((control.OUT / name).read_bytes())
    write(OUT / "export-source.json", checks)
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
