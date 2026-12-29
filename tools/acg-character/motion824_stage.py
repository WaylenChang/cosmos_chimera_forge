"""Build a separate armed-motion room from the checked 823F pair."""

import os

os.environ["ROOM823"] = "823f"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import struct
import sys
import time
import socket
import subprocess
import tempfile
import gc
from unittest.mock import patch
from pathlib import Path
import motion823_stage as base
from motion823_stage import (
    c,
    m,
    read,
    write,
    control,
    ENTRY,
    digest,
    read_pose,
    world,
    SIDES,
    segments,
    entry,
    shared,
)
from motion824_scan import owner, solve, check, report
from motion821_arms import carry_seam
from motion823_fair import relax
from motion824_clock import retime
from motion824_polish import release, crossing

TAG = os.getenv("ROOM824", "824")
PORT = {k: 19715 + i for i, k in enumerate(["824"] + ["824" + j for j in "bcdefghij"])}[
    TAG
]
STAGE = base.STAGE.with_name("motion" + TAG)
HOME = base.HOME.with_name("motion824")
OUT = HOME / TAG
META = STAGE / "824.json"
URL = f"http://127.0.0.1:{PORT}"
HERE = Path(__file__).resolve().parent


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(base.META)
    m.room.verify(base.STAGE, False, read(base.META), base.URL, ENTRY)
    print("Verified", TAG, URL, flush=True)


def bake(s):
    plans = read(base.OUT / "plans.json")
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    sources = {r["from"] for r in s.routes.values()}
    parents, loops, changes, clocks, rows, profiles = {}, {}, {}, {}, {}, {}
    for i, k in enumerate(sorted(s.clips, key=lambda k: k in s.routes)):
        r = s.menu.get(k, {})
        if r.get("family") in (None, "unarmed") and k != "chr_atk_boomerang_catch":
            continue
        if i % 100 == 0:
            print("Solving", i, k, flush=True)
        profile = profiles[k] = owner(k, r)
        plan = plans[k]
        hz, loop = plan["hz"], plan["loop"]
        route = s.routes.get(k)
        q = read_pose(s, k)
        W = world(q, s.b)
        cut = -1
        for side in SIDES:
            q.update(solve(W, side, hz, loop, profile["bias"]))
        if route:
            prior = parents[route["from"]]
            idx = entry(q, prior, route)
            cut = len(idx) - 1
            carry_seam(q, prior, cut, idx[-1], s.b)
            shared(q, prior, route)
        trial = check(q, s.b)
        for side in SIDES:
            if trial[side]["wrist"] > 122 and r.get("family") == "heavy":
                release(q, W, side, hz, cut)
                trial = check(q, s.b)
        if trial["motion"]["delta"] > 18 or trial["motion"]["frame"] > 38:
            for side in SIDES:
                relax(q, W, side, hz, loop, cut)
                if trial["motion"]["delta"] > 26:
                    relax(q, W, side, hz, loop, cut)
        if trial["motion"]["delta"] > 22 or trial["motion"]["frame"] > 38:
            for j in range(5):
                current = check(q, s.b)["motion"]
                if current["delta"] < 22 and current["frame"] < 39:
                    break
                for side in SIDES:
                    relax(q, W, side, hz, loop, cut, 0.92)
        for side in SIDES:
            crossing(q, W, side, hz, cut)
        if route:
            shared(q, prior, route)
        if "_whirlwind_loop" in k or "_flurry_loop" in k:
            loops[k] = q
        seg = segments.sibling(k)
        if seg:
            segments.join(q, W, loops[seg[0]], seg[1])
        if k in sources:
            parents[k] = q
        rows[k] = check(q, s.b)
        clock = retime(s, k, q, binary, profile)
        if clock:
            clocks[k] = clock
            edits = clock["changes"]
            if clock["props"]:
                s.edits[k] = True
        else:
            edits = base.append(s, k, q, binary)
        if edits:
            changes[k] = edits
    for name, data in dict(
        plans=plans,
        routes=s.routes,
        changes=changes,
        clock=clocks,
        profiles=profiles,
        fit=rows,
    ).items():
        write(OUT / (name + ".json"), data)
    print("Packing", len(changes), len(clocks), flush=True)
    report(rows)
    used = {s.menu[k]["camera"] for k in s.edits}
    s.groups = {cam: g for cam, g in s.groups.items() if cam in used}
    print("Props", sorted(used), flush=True)
    with patch.object(c, "connect", lambda js: js):
        js = s.player()
    s.groups.clear()
    gc.collect()
    title = "823F · 雨森 肩肘與握姿"
    assert js.count(title) == 2
    return js.replace(title, TAG.upper() + " · 雨森 揮擊與握姿"), c.prune(
        m.encode(s.d, binary), OUT / "prune.json", count=len(s.clips)
    )


def build():
    start = time.monotonic()
    assert not STAGE.exists()
    with socket.socket() as sock:
        assert sock.connect_ex(("127.0.0.1", PORT)) != 0
    pins = read(base.META)
    assert (
        pins["inputs"]["studio.js"]
        == "9f5a288956a37718a362c27946533db133f405527fa7de0e6df8cbf8baf0ce81"
    )
    assert (
        pins["inputs"][m.MODEL]
        == "b6b51e6081e218930a5254816e7099aaae48aeffd84cc288db7c168197f196b5"
    )
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "baseline.json", pins)
    write(
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion824_*.py")}
    )
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            src = base.STAGE / k
            assert digest(src) == h, k
            (dest / k).hardlink_to(src)
        m.room.verify(dest, False, pins, base.URL, ENTRY)
        js, glb = bake(c.Study(dest))
        runner = base.base.base.src.once(
            (dest / "verify.cjs").read_text("utf8"), base.URL + "/", URL + "/"
        )
        for k, data in [
            ("studio.js", js.encode()),
            ("verify.cjs", runner.encode()),
            (m.MODEL, glb),
        ]:
            fresh = dest / ("new-" + k)
            fresh.write_bytes(data)
            if k.endswith("js"):
                subprocess.run(["node", "--check", fresh], check=True)
            fresh.replace(dest / k)
            pins["inputs"][k] = digest(dest / k)
        write(dest / META.name, pins)
        write(dest / "stage.json", dict(port=PORT))
        m.room.verify(dest, False, pins, URL, ENTRY)
        dest.rename(STAGE)
    print(
        URL,
        pins["inputs"][m.MODEL],
        round(time.monotonic() - start, 2),
        "s",
        flush=True,
    )


if __name__ == "__main__":
    if "--serve" in sys.argv:
        with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
            m.room.verify(STAGE, False, read(META), URL, ENTRY)
            control.base.serve()
    elif "--verify" in sys.argv:
        verify()
    else:
        build()
