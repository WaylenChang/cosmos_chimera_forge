"""Refine small residual bends and local roll accelerations on the final event grid."""

from motion824_stage import (
    base,
    c,
    m,
    read,
    write,
    digest,
    ENTRY,
    read_pose,
    world,
    SIDES,
    shared,
    check,
    report,
    HOME,
    HERE,
)
from motion824_polish import crossing
from motion822_body import norm, dot, unit, np
from motion821_arms import rotation, mv, ramp
from motion822_solve import quat
from motion810_blades import tr, swing
from motion822_check import increments
import struct
import socket
import subprocess
import tempfile
from pathlib import Path

SRC = base.STAGE.with_name("motion824b")
DEST = base.STAGE.with_name("motion824d")
OUT = HOME / "824d"


def refine(q, W, side, cut, hz, loop):
    keys = [side + x for x in ("UpperArm", "LowerArm", "Hand")]
    (U, A), (L, E), (H, P) = [W[n] for n in keys]
    S = W[side + "Shoulder"][0]
    chest = W["UpperChest"][0][:, :, 1]
    axis = unit(P - A)
    center = axis * dot(E - A, axis)[:, None]
    radial = E - A - center
    t = q["time"] * 30
    # Preserve the first distinct tick after the input cut to retain entry velocity.
    support = ramp((t - max(0, cut + 1)) / 2) * ramp((t[-1] - t) / 2)
    # Swivel only along the available tangent, with a wide smooth envelope.
    for j in range(6):
        y = dot(radial, chest)
        if y.max() < 0.00001:
            break
        i = y.argmax()
        z = dot(np.cross(axis, radial), chest)
        if np.hypot(y[i], z[i]) < 1e-8 or not support[i]:
            break
        delta = -np.copysign(
            min(0.25, np.arcsin(np.clip(y[i] / np.hypot(y[i], z[i]), 0, 1)) + 0.014),
            z[i],
        )
        radial = mv(
            rotation(axis, delta * (1 - ramp(abs(t - t[i]) / 4)) * support), radial
        )
    G = A + center + radial
    U = swing(E - A, G - A) @ U
    L = swing(P - E, P - G) @ L
    upper = unit(G - A)
    lower = unit(P - G)
    step = hz // 30

    def angles(u, forearm):
        return [quat(tr(S) @ u), quat(tr(u) @ forearm), quat(tr(forearm) @ H)]

    def peaks(u, forearm):
        x = np.stack([v[::step] for v in angles(u, forearm)], axis=1)
        v = increments(x)
        return np.diff(v, axis=0), norm(v).max()

    # Adjacent twists of opposite sign cancel in the palm. Recompute the
    # full SO(3) difference for each pulse, including its two neighbours.
    for j in range(12):
        err, peak = peaks(U, L)
        i, bone = np.unravel_index(norm(err).argmax(), err.shape[:2])
        if norm(err[i, bone]) < 23.7:
            break
        tick = i + 1
        w = np.exp(-(((t - tick) / 0.92) ** 2)) * support
        if w[tick * step] < 0.35:
            break

        def adjust(r):
            return rotation(upper, r[0] * w) @ U, rotation(lower, r[1] * w) @ L

        s = 0.012
        grad = np.stack(
            [
                (peaks(*adjust(r))[0][i, bone] - err[i, bone]) / s
                for r in ((s, 0), (0, s))
            ],
            axis=-1,
        )
        turn = -np.linalg.solve(grad.T @ grad + np.eye(2) * 75, grad.T @ err[i, bone])
        best = norm(err[i, bone])
        old = best
        for scale in (0.12, 0.25, 0.42, 0.065):
            u, forearm = adjust(np.clip(turn * scale, -0.055, 0.055))
            change, vmax = peaks(u, forearm)
            cost = norm(change).max() + max(0, vmax - max(peak, 40))
            if cost < best:
                best = cost
                save = (u, forearm)
        if best >= old - 0.005:
            break
        U, L = save
    for n, val in zip(keys, angles(U, L)):
        q[n] = val


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    prior = read(HOME / "824b" / "arms.json")
    plans = read(HOME / "824b" / "plans.json")
    changes = read(HOME / "824b" / "changes.json")
    parents = {}
    sources = {r["from"] for r in s.routes.values()}
    edits = {}
    for k in sorted(prior, key=lambda x: x in s.routes):
        route = s.routes.get(k)
        row = prior[k]
        if (
            max(row[side]["pole"] for side in SIDES) < 0
            and row["motion"]["delta"] < 24.6
            and not (route and route["from"] in parents)
        ):
            continue
        q = read_pose(s, k)
        plan = plans[k]
        W = world(q, s.b)
        for side in SIDES:
            refine(q, W, side, route["tick"] if route else -1, plan["hz"], plan["loop"])
            crossing(
                q,
                W,
                side,
                plan["hz"],
                round(route["tick"] * plan["hz"] / 30) if route else -1,
            )
        if route and route["from"] in parents:
            shared(q, parents[route["from"]], route)
        if k in sources:
            parents[k] = q
        edit = base.append(s, k, q, binary)
        if edit:
            changes[k] = sorted(set(changes.get(k, []) + edit))
            edits[k] = edit
            prior[k] = check(q, s.b)
    write(OUT / "trim.json", edits)
    write(OUT / "changes.json", changes)
    write(OUT / "fit.json", prior)
    report(prior)
    return c.prune(m.encode(s.d, binary), OUT / "prune.json", count=len(s.clips))


def pack_room(source_tag, dest_tag, port, source_port, pin, writer):
    SRC = base.STAGE.with_name("motion" + source_tag)
    DEST = base.STAGE.with_name("motion" + dest_tag)
    OUT = HOME / dest_tag
    url = f"http://127.0.0.1:{port}"
    assert not DEST.exists()
    with socket.socket() as sock:
        assert sock.connect_ex(("127.0.0.1", port)) != 0
    pins = read(SRC / "824.json")
    assert pins["inputs"][m.MODEL] == pin
    OUT.mkdir(parents=True, exist_ok=True)
    write(OUT / "baseline.json", read(base.META))
    write(OUT / ("source" + source_tag + ".json"), pins)
    write(
        OUT / "sources.json", {p.name: digest(p) for p in HERE.glob("motion824_*.py")}
    )
    for name in ("plans", "routes", "clock", "profiles"):
        write(OUT / (name + ".json"), read(HOME / source_tag / (name + ".json")))
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        dest = Path(tmp) / DEST.name
        dest.mkdir()
        for k, h in (pins["inputs"] | pins["generated"]).items():
            assert digest(SRC / k) == h
            (dest / k).hardlink_to(SRC / k)
        s = c.Study(dest)
        packed = writer(s)
        glb, player = packed if isinstance(packed, tuple) else (packed, s.js)
        js = player.replace(
            source_tag.upper() + " · 雨森 揮擊與握姿",
            dest_tag.upper() + " · 雨森 揮擊與握姿",
        )
        assert js.count(dest_tag.upper() + " · 雨森 揮擊與握姿") == 2
        runner = base.base.base.src.once(
            (dest / "verify.cjs").read_text("utf8"),
            f"http://127.0.0.1:{source_port}/",
            url + "/",
        )
        for k, v in [
            ("studio.js", js.encode()),
            ("verify.cjs", runner.encode()),
            (m.MODEL, glb),
        ]:
            tmpfile = dest / ("new-" + k)
            tmpfile.write_bytes(v)
            if k.endswith("js"):
                subprocess.run(["node", "--check", tmpfile], check=True)
            tmpfile.replace(dest / k)
            pins["inputs"][k] = digest(dest / k)
        write(dest / "824.json", pins)
        write(dest / "stage.json", dict(port=port))
        m.room.verify(dest, False, pins, url, ENTRY)
        dest.rename(DEST)
    print(pins["inputs"][m.MODEL])


if __name__ == "__main__":
    pack_room(
        "824b",
        "824d",
        19718,
        19716,
        "46d4aaa723ba728dce443d924505d8778a4fa54c24358842a0fe90d17d1b9ade",
        bake,
    )
