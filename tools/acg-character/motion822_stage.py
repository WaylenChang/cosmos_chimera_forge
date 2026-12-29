"""Isolated 822 revision. Reuse the 821E room, event maps and equipment."""

import os

os.environ["ROOM821"] = "821e"
import struct
import sys
import time
from scipy.spatial.transform import Rotation as R
from motion810_blades import swing
from pathlib import Path
from unittest.mock import patch
import motion821_stage as base
from motion821_stage import c, m, read, write, digest, ENTRY, control
from motion821_arms import carry_seam, LIMBS, ramp
import numpy as np
from motion822_body import BONES, read_pose, profile, world, norm, SIDES, matrix, tr
from motion822_solve import solve, quat, scaled

TAG = os.getenv("ROOM822", "822d")
PORT = {"822": 19700, "822b": 19701, "822c": 19702, "822d": 19703}[TAG]
URL = f"http://127.0.0.1:{PORT}"
STAGE = base.STAGE.with_name("motion" + TAG)
META = STAGE / "822.json"
HOME = base.HOME.with_name("motion822")
OUT = HOME / TAG
HERE = Path(__file__).resolve().parent


def verify():
    with patch.multiple(control.base, STAGE=STAGE, META=META, URL=URL, ENTRY=ENTRY):
        control.base.verify()
    assert read(OUT / "baseline.json") == read(base.META)
    m.room.verify(base.STAGE, False, read(base.META), base.URL, ENTRY)
    print("Verified", TAG, URL, flush=True)


def join(q, prior, route, b, armed):
    rate = round(1 / q["time"][1] / 30)
    ratio = round(q["time"][1] / prior["time"][1])
    assert ratio >= 1 and abs(q["time"][1] - ratio * prior["time"][1]) < 1e-7
    end = route["tick"] * rate
    j = route["offset"] * rate * ratio
    idx = j + ratio * np.arange(end + 1)
    if armed:
        assert rate == 4
        carry_seam(q, prior, end, idx[-1], b)
    trunk = world(q, b)
    weight = 1 - ramp((q["time"] - q["time"][end]) / 0.17)
    for n in BONES:
        if n == "Root":
            continue
        val = prior[n][idx]
        if not (armed and n in LIMBS):
            M = matrix(q[n])
            delta = matrix(val[-1:]) @ M[end].T
            q[n] = quat(scaled(np.broadcast_to(delta, M.shape), weight) @ M)
        q[n][: end + 1] = val
    # Preserve the upper chest and limb centers exactly after the rotation
    # offsets have decayed in each local frame.
    section = slice(end + 1, end + 1 + 6 * rate)
    prev = trunk["Root"][0][section]
    for n, child in (
        ("Hips", "Spine"),
        ("Spine", "Chest"),
        ("Chest", "UpperChest"),
        ("UpperChest", None),
    ):
        target = trunk[n][0][section]
        if child:
            v = b[n][:3, :3].T @ (b[child][:3, 3] - b[n][:3, 3])
            x = prev @ matrix(q[n][section])
            target = swing(x @ v, target @ v) @ x
        q[n][section] = quat(tr(prev) @ target)
        prev = target
    # A short punch plants on the first distinct tick. An extrapolated
    # shin velocity would pull the ankle off its baked landing point.
    if not armed and route["tick"] == 6:
        return
    # Carry the outgoing bend velocity into a branch, releasing over three ticks.
    for side in SIDES:
        for part in ("UpperLeg", "LowerLeg", "Foot"):
            n = side + part
            x = matrix(q[n])
            a = R.from_matrix(x[end] @ x[end - rate].T).as_rotvec()
            v = R.from_matrix(x[end + rate] @ x[end].T).as_rotvec()
            delta = a - v
            if norm(delta) < 0.18:
                continue
            phase = np.arange(1, 3 * rate + 1) / rate
            gain = 0.78 * phase * (1 - ramp((phase - 1) / 2))
            j = slice(end + 1, end + 1 + len(gain))
            q[n][j] = quat(R.from_rotvec(gain[:, None] * delta).as_matrix() @ x[j])


def append(s, k, q, binary):
    edited = []
    clip = s.clips[k]
    for h in clip["channels"]:
        n = s.d["nodes"][h["target"]["node"]]["name"]
        if n not in BONES or h["target"]["path"] != "rotation":
            continue
        u = clip["samplers"][h["sampler"]]
        old = s.a(u["output"])
        v = q[n]
        if np.max(np.minimum(norm(v - old), norm(v + old))) < 1e-6:
            continue
        assert np.max(abs(norm(v) - 1)) < 2e-5, (k, n)
        data = np.ascontiguousarray(m.continuous(v), dtype="<f4").tobytes()
        i = len(s.d["bufferViews"])
        s.d["bufferViews"].append(
            dict(buffer=0, byteOffset=len(binary), byteLength=len(data))
        )
        binary.extend(data)
        u["output"] = len(s.d["accessors"])
        s.d["accessors"].append(
            dict(bufferView=i, componentType=5126, type="VEC4", count=len(v))
        )
        edited.append(n)
    return edited


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    sources = {r["from"] for r in s.routes.values()}
    parents = {}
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
        plan, belt, masks = profile(
            k, r, src, W, s.b, plans[route["from"]] if route else None, route
        )
        plans[k] = plan
        q = solve(k, r, src, W, s.b, plan, belt, masks, route)
        if route:
            join(q, parents[route["from"]], route, s.b, r["family"] != "unarmed")
        if k in sources:
            parents[k] = q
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
    with base.socket.socket() as sock:
        assert sock.connect_ex(("127.0.0.1", PORT)) != 0
    pins = read(base.META)
    assert (
        pins["inputs"]["studio.js"]
        == "713af921d3880c74e1884cb6c93bc0fe9ab2d90c9fa25c572cf4b3bed5cdd7c1"
    )
    assert (
        pins["inputs"][m.MODEL]
        == "0ad9fdb75bc288d567e6dd791d87dae829f1ab3db6d88642c4a5e66745ca6160"
    )
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "baseline.json", pins)
    write(
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion822_*.py")}
    )
    with base.tempfile.TemporaryDirectory(dir=STAGE.parent) as tmp:
        dest = Path(tmp) / STAGE.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            src = base.STAGE / k
            assert digest(src) == h, k
            (dest / k).hardlink_to(src)
        m.room.verify(dest, False, pins, base.URL, ENTRY)
        s = c.Study(dest)
        assert s.js.count("821E · 雨森 持武連招") == 2
        js = s.js.replace("821E · 雨森 持武連招", TAG.upper() + " · 雨森 步態與連招")
        runner = base.src.once(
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
                base.subprocess.run(["node", "--check", fresh], check=True)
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
