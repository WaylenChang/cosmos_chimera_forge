"""Stage an immutable 807B descendant. Pilot uses the unchanged 807B model."""

import os

os.environ["AMEMORI807_B"] = "1"
os.environ.pop("AMEMORI807_C", None)
import socket
import struct
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

import motion807_stage as base
from motion807_stage import (
    ENTRY,
    channel_data,
    compress,
    digest,
    dumps,
    edit_track,
    group,
    m,
    np,
    once,
    prune,
    read,
    write,
)
from motion808_perf import optimize

PILOT = "--pilot" in sys.argv
TAG = "808p" if PILOT else "808"
STAGE = base.STAGE.with_name("motion" + TAG)
OUT = base.OUT.with_name("room" + TAG)
HOME = base.HOME.with_name("motion808")
META = STAGE / "808.json"
PORT = 19624 if PILOT else 19623
URL = f"http://127.0.0.1:{PORT}"


def integrate(js, dest):
    original = {r["clip"]: r for r in read(base.OUT / "trial.json")}
    groups = defaultdict(list)
    rows = []
    for branch in ("heavy", "dual", "shield"):
        for row in read(HOME / branch / "trial.json"):
            k = row["clip"]
            before = original[k]
            assert row["folder"] == branch and row["source"] != before["source"]
            for key in (
                "frames",
                "events",
                "camera",
                "held",
                "stem",
                "family",
                "template",
            ):
                assert row[key] == before[key], (k, key)
            groups[row["camera"]].append(row)
            rows.append(row)
    changed = [r["clip"] for r in rows]
    assert len(set(changed)) == len(rows) and len(rows) > 0
    raw, d, a = m.read(base.STAGE / m.MODEL)
    clips = {c["name"]: c for c in d["animations"]}
    binary = bytearray(raw[28 + struct.unpack_from("<I", raw, 12)[0] :])
    counts = len(d["accessors"]), len(d["bufferViews"]), len(binary)
    for tag, batch in groups.items():
        i, j, g = group(js, tag)
        for row in batch:
            k = row["clip"]
            path = HOME / row["folder"] / row["file"]
            assert digest(path) == row["source"]
            q = dict(np.load(path))
            clip = clips[k]
            ext = dict(clip["extras"])
            channel_data(q, d, binary, clip, row)
            assert ext["events30"] == clip["extras"]["events30"]
            clip["extras"] = dict(ext, study="808")
            g["tracks"][k] = edit_track(row, g["tracks"][k], q, js)
        js = js[:i] + dumps(g) + js[j:]
    compress(d, binary, *counts, [clips[k] for k in changed])
    dest.write_bytes(prune(m.encode(d, binary), OUT / "prune.json", count=len(clips)))
    write(OUT / "trial.json", rows)
    write(
        OUT / "plan.json",
        dict(
            total=len(clips),
            revised=changed,
            added=[],
            control=read(base.META)["inputs"],
        ),
    )
    return js


def build():
    base.verify()
    pins = read(base.META)
    assert pins["inputs"]["studio.js"].startswith("924da69c") and pins["inputs"][
        m.MODEL
    ].startswith("37fb9a76")
    with socket.socket() as sock:
        assert not STAGE.exists() and sock.connect_ex(("127.0.0.1", PORT)) != 0
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as temp:
        dest = Path(temp) / STAGE.name
        dest.mkdir()
        js = (base.STAGE / "studio.js").read_text("utf8")
        if PILOT:
            write(
                OUT / "plan.json",
                dict(
                    total=read(base.OUT / "plan.json")["total"],
                    revised=[],
                    added=[],
                    control=pins["inputs"],
                ),
            )
        else:
            js = integrate(js, dest / m.MODEL)
        js = (
            optimize(js, PILOT)
            .replace("807B · 雨森 武器攻防", TAG.upper() + " · 雨森 武器攻防")
            .replace("雨森 807 武器動作", "雨森 " + TAG.upper() + " 武器動作")
        )
        for key, want in (pins["inputs"] | pins["generated"]).items():
            src, slot = base.STAGE / key, dest / key
            assert digest(src) == want
            if key in ("studio.js", "verify.cjs"):
                data = (
                    js
                    if key == "studio.js"
                    else once(
                        src.read_text("utf8"), "127.0.0.1:19621", f"127.0.0.1:{PORT}"
                    )
                )
                slot.write_bytes(data.encode())
                subprocess.run(["node", "--check", str(slot)], check=True)
            elif not slot.exists():
                slot.hardlink_to(src)
            if key in pins["inputs"]:
                pins["inputs"][key] = digest(slot)
        write(OUT / "menu.json", read(base.OUT / "menu.json"))
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(URL, pins["inputs"]["studio.js"], pins["inputs"][m.MODEL])


def verify():
    with patch.multiple(base, STAGE=STAGE, META=META, URL=URL):
        base.verify()
    print("Verified", TAG, URL)


def serve():
    with patch.multiple(base, STAGE=STAGE, META=META, URL=URL):
        m.room.verify(STAGE, False, read(META), URL, ENTRY)
        base.serve()


if __name__ == "__main__":
    if "--serve" in sys.argv:
        serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
