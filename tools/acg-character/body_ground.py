"""Fit world-speed residuals after resizing. Never edit the initial shape study."""

import argparse
import json
import numpy as np

import body_profile as p
from body_profile import ik, m, b, require, dump
import stance_xz as xz

DEST = p.DEST.with_name("body-profile-1229-ground")
PORT = 19861
ACTIONS = p.control.FOCUS | {"chr_idle"}
LEGS = {s + part for s in ik.SIDES for part in ("UpperLeg", "LowerLeg", "Foot")}


def fit(rig, surfaces, style, name, tracks):
    result = tracks.copy()
    report = {}
    for side in ik.SIDES:
        foot = side + "Foot"
        base = ik.pose(rig, tracks)
        rot, a = base(foot)
        surface = surfaces[style, side]
        idle = name == "chr_idle"
        if idle:
            y = ik.floor(base, surface)
            ik.solve(rig, result, side, -y)
            gain = 1
        else:
            y, velocity = xz.sample(base, surface, len(a), name)
            delta, _ = xz.fit(a, y, velocity, name)
            # One small bounded residual pass. Never change flight or ankle extrema.
            cap = min(1.0, 0.014 / max(np.linalg.norm(delta, axis=1).max(), 1e-9))
            mask = np.maximum(y[:-1], y[1:]) <= 0.005

            def errors(v):
                return np.linalg.norm(v[mask], axis=1) * 1000

            prior = errors(velocity)
            for gain in (cap, 0.5 * cap, 0.25 * cap, 0.0):
                trial = result.copy()
                if gain:
                    xz.apply(rig, trial, side, gain * delta, name != "chr_jump")
                after = ik.pose(rig, trial)
                h, vel = xz.sample(after, surface, len(a), name)
                err = errors(vel)
                if (
                    err.sum() <= prior.sum() + 1e-5
                    and err.max(initial=0) <= prior.max(initial=0) + 1e-5
                ):
                    result = trial
                    break
        end = ik.pose(rig, result)
        rot2, ankle = end(foot)
        z = ik.floor(end, surface)
        span = 1000 * np.max(abs(np.ptp(ankle, axis=0) - np.ptp(a, axis=0)))
        roll = np.max(np.degrees((rot.inv() * rot2).magnitude()))
        require(
            roll < 0.0001 and (idle or (span < 0.01 and max(abs(y - z)) < 0.000002)),
            (side, name, span, roll),
        )
        if name == "chr_jump":
            require(np.max(abs(a[10:22] - ankle[10:22])) < 1e-7, name)
        report[side] = dict(
            gain=gain,
            span_mm=span,
            roll_deg=roll,
            prior_mm=y * 1000,
            final_mm=z * 1000,
            delta_mm=1000 * (ankle - a),
        )
    return result, report


def build():
    DEST.mkdir(exist_ok=False)
    out = DEST / "acceptance"
    out.mkdir()
    source = json.loads((p.DEST / "motion.json").read_bytes())
    studio = (p.DEST / "studio.js").read_text(encoding="utf8")
    require(b.hash_file(p.DEST / "studio.js") == source["player"], "Control player")
    literal = studio.split(" const supportData=")[1].split(";")[0]
    bank = json.loads(literal)
    info = json.loads((p.DEST / "motion.json").read_bytes())
    info["shape"] = b.hash_file(p.DEST / "motion.json")
    for file in ("body_ground.py", "stance_xz.py", "support_ik.py"):
        info["inputs"][file] = b.hash_file(p.HERE / file)
    for role in m.ROLES:
        path = p.DEST / (role + ".glb")
        require(b.hash_file(path) == source["roles"][role]["sha256"], role)
        raw, g, a = b.read(path)
        rig, profile, surfaces, shoes = ik.measure(g, a)
        stats = {}
        for name, c in b.catalog(g).items():
            if name not in ACTIONS:
                continue
            t, d = m.tracks(g, a, c, b.CORE)
            stats[name] = {}
            bank[role].setdefault(name, {})
            for style in ik.STYLES:
                v = p.variants(bank, role, name, style, d) if name != "chr_idle" else d
                data, row = fit(rig, surfaces, style, name, v)
                stats[name][style] = row
                bank[role][name][style] = {
                    n: data[n, "rotation"].ravel().tolist() for n in sorted(LEGS)
                }
            for ch in c["channels"]:
                n = g["nodes"][ch["target"]["node"]]["name"]
                if n in LEGS and ch["target"]["path"] == "rotation":
                    a(c["samplers"][ch["sampler"]]["output"])[:] = np.array(
                        bank[role][name]["original"][n]
                    ).reshape(-1, 4)
        target = DEST / path.name
        target.write_bytes(raw)
        _, new, arr = b.read(target)
        _, src, old = b.read(path)
        require(new == src, role)
        for name, c in b.catalog(g).items():
            t, d = m.tracks(new, arr, c, b.CORE)
            grid, prev = m.tracks(src, old, c, b.CORE)
            require(np.array_equal(t, grid), name)
            for key, val in d.items():
                if name in ACTIONS and key[0] in LEGS and key[1] == "rotation":
                    require(
                        np.array_equal(
                            val.ravel(), bank[role][name]["original"][key[0]]
                        ),
                        name,
                    )
                else:
                    require(np.array_equal(val, prev[key]), (name, key))
        info["roles"][role]["sha256"] = b.hash_file(target)
        (out / (role + ".json")).write_text(dump(dict(shoes=shoes, contacts=stats)))
        print(
            role,
            profile["height_cm"],
            "idle extrema",
            [
                (
                    style,
                    *[
                        round(float(f(stats["chr_idle"][style][s]["final_mm"])), 4)
                        for s in ik.SIDES
                        for f in (min, max)
                    ],
                )
                for style in ik.STYLES
            ],
            flush=True,
        )
    player = studio.replace(literal, dump(bank)).replace(
        "體態 1229", "體態 1229 · 接地"
    )
    (DEST / "studio.js").write_bytes(player.encode())
    (DEST / "verify.cjs").write_bytes(
        (p.DEST / "verify.cjs").read_bytes().replace(b":19860/", b":19861/")
    )
    (DEST / "stage.json").write_text(dump(dict(port=PORT)))
    info["player"] = b.hash_file(DEST / "studio.js")
    (DEST / "motion.json").write_text(dump(info))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for mode in ["build", "live", "serve"]:
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.build:
        build()
    info = json.loads((DEST / "motion.json").read_bytes())
    require(b.hash_file(p.DEST / "motion.json") == info["shape"], "Shape drift")
    with p.control.patch.multiple(
        p.control.vertical, DEST=DEST, PORT=PORT, URL=f"http://127.0.0.1:{PORT}/"
    ):
        p.control.vertical.check(args.live)
    if args.serve:
        with b.duo.base.room(DEST) as server:
            for file in [
                *b.duo.base.RESOURCES.glob("*.bin"),
                b.duo.base.RESOURCES / "original.json",
                DEST / "motion.json",
            ]:
                server.room_overrides["/" + file.name] = file
            server.serve_forever()
