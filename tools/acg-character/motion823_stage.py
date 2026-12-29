"""Build an isolated sibling of the verified 822D room."""

import os

os.environ["ROOM822"] = "822d"
import struct
import sys
import time
import socket
import tempfile
import subprocess
from pathlib import Path
from unittest.mock import patch
import numpy as np
import motion822_stage as base
from motion822_stage import c, m, read, write, digest, ENTRY, control, append
from motion822_body import read_pose, profile, world, SIDES
from motion823_arms import fit, PARTS
from motion823_fair import relax
from motion823_polish import heal, sweep
import motion823_segments as segments
from motion823_support import LEG, stance
from functools import lru_cache


@lru_cache(maxsize=1)
def reference():
    # Keep the exact same support intervals and belt speed as the 822D comparison.
    return (
        c.Study(base.base.STAGE),
        read(base.OUT / "plans.json"),
        read(base.OUT / "pairs.json"),
    )


def frozen(k, r, src, W, b, source, route):
    study, plans, _ = reference()
    old = read_pose(study, k)
    assert np.array_equal(old["time"], src["time"])
    data = profile(k, r, old, world(old, study.b), study.b, source, route)
    assert data[0] == plans[k], k
    return data


TAG = os.getenv("ROOM823", "823")
PORT = {
    key: 19704 + i for i, key in enumerate(["823"] + ["823" + k for k in "bcdefghijk"])
}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = base.STAGE.with_name("motion" + TAG)
META = STAGE / "823.json"
HOME = base.HOME.with_name("motion823")
OUT = HOME / TAG
HERE = Path(__file__).resolve().parent


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(base.META)
    m.room.verify(base.STAGE, False, read(base.META), base.URL, ENTRY)
    print("Verified", TAG, URL, flush=True)


def entry(q, prior, route):
    rate = round(1 / q["time"][1] / 30)
    ratio = round(q["time"][1] / prior["time"][1])
    assert ratio >= 1 and abs(q["time"][1] - ratio * prior["time"][1]) < 1e-7
    return (route["offset"] * rate + np.arange(route["tick"] * rate + 1)) * ratio


def shared(q, prior, route):
    idx = entry(q, prior, route)
    for side in SIDES:
        for n in PARTS + LEG:
            q[side + n][: len(idx)] = prior[side + n][idx]


def solve(k, src, W, b, plan, route, parents, belt, masks, stops):
    q = {n: v.copy() for n, v in src.items()}
    for side in SIDES:
        prefix = None
        if route:
            prior, V, U = parents[route["from"]]
            idx = entry(q, prior, route)
            da, de = [
                V[side + n][1][idx[-1]] - U[side + n][1][idx[-1]]
                for n in ("UpperArm", "LowerArm")
            ]
            prefix = len(idx) - 1, da, de
        q.update(fit(W, side, plan["hz"], plan["loop"], prefix))
    if route:
        shared(q, prior, route)
    before = reference()[2][k]["after"]
    if (
        before["jump"]
        or before["wrap"]["flag"]
        and plan["loop"]
        or any(n.endswith(("Radial", "Flex")) for n in before["outside"])
    ):
        for side in SIDES:
            relax(q, W, side, plan["hz"], plan["loop"], len(idx) - 1 if route else -1)
            heal(
                q,
                W,
                side,
                plan["hz"],
                plan["loop"],
                len(idx) - 1 if route else -1,
                sorted(j - 4 for j in stops if j > 4) if k.endswith("_crouch") else (),
            )
            if k.startswith("chr_atk_melee_front_") or k == "chr_atk_sword_2h_sweep_r":
                relax(q, W, side, plan["hz"], False, len(idx) - 1, scale=0.52)
    if k == "chr_atk_sword_2h_sweep_r":
        sweep(q, W)
    stance(k, q, W, b, plan, belt, masks, before, stops, len(idx) - 1 if route else -1)
    return q


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    sources = {r["from"] for r in s.routes.values()}
    parents = {}
    loops = {}
    stops = {
        k: {r["tick"] + r["offset"] for r in s.routes.values() if r["from"] == k}
        for k in sources
    }
    changes = {}
    plans = {}
    assert sources.isdisjoint(s.routes)
    for i, k in enumerate(sorted(s.clips, key=lambda k: k in s.routes)):
        if i % 150 == 0:
            print("Solving", i, k, flush=True)
        r = s.menu.get(k, {})
        route = s.routes.get(k)
        src = read_pose(s, k)
        W = world(src, s.b)
        plan, belt, masks = frozen(
            k, r, src, W, s.b, plans[route["from"]] if route else None, route
        )
        plans[k] = plan
        q = solve(k, src, W, s.b, plan, route, parents, belt, masks, stops.get(k, ()))
        if route:
            shared(q, parents[route["from"]][0], route)
        if "_whirlwind_loop" in k or "_flurry_loop" in k:
            loops[k] = q
        segment = segments.sibling(k)
        if segment:
            loop, opening = segment
            segments.join(q, W, loops[loop], opening)
        if k in sources:
            parents[k] = q, world(q, s.b), W
        edits = append(s, k, q, binary)
        if edits:
            changes[k] = edits
    write(OUT / "plans.json", plans)
    write(OUT / "changes.json", changes)
    write(OUT / "routes.json", s.routes)
    print("Packing", len(changes), flush=True)
    return c.prune(m.encode(s.d, binary), OUT / "prune.json", count=len(s.clips))


def build():
    start = time.monotonic()
    assert not STAGE.exists()
    with socket.socket() as sock:
        assert sock.connect_ex(("127.0.0.1", PORT)) != 0
    pins = read(base.META)
    assert (
        pins["inputs"]["studio.js"]
        == "b5b2aae13324446481b5878d0fc6a67d9fd76cd105441d4c4dc04d2dfe053ac4"
    )
    assert (
        pins["inputs"][m.MODEL]
        == "57aec02fa5157155a256eff2263fa6f2bf37b426d7fa146011106bbc5210bd06"
    )
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "baseline.json", pins)
    write(
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion823_*.py")}
    )
    with tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            src = base.STAGE / k
            assert digest(src) == h, k
            (dest / k).hardlink_to(src)
        m.room.verify(dest, False, pins, base.URL, ENTRY)
        s = c.Study(dest)
        assert s.js.count("822D · 雨森 步態與連招") == 2
        js = s.js.replace("822D · 雨森 步態與連招", TAG.upper() + " · 雨森 肩肘與握姿")
        runner = base.base.src.once(
            (dest / "verify.cjs").read_text("utf8"), base.URL + "/", URL + "/"
        )
        for k, data in (
            ("studio.js", js.encode()),
            ("verify.cjs", runner.encode()),
            (m.MODEL, bake(s)),
        ):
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
