"""Build support variants without changing the 828 control or the sealed meshes."""

import argparse, json, struct
from urllib.request import urlopen
from hashlib import sha256
import numpy as np
import shared_motion_room as b
import shared_motion as m
from support_ik import measure, correct, STYLES, require

DEST = b.DEST.with_name(b.DEST.name + "-ik")
PORT = 19858
URL = f"http://127.0.0.1:{PORT}/"
FOCUS = m.GAITS | {"chr_jump"}


def dump(v):
    return json.dumps(
        v, default=lambda x: x.tolist(), allow_nan=False, separators=(",", ":")
    )


def sync(name, t, original, source, target, base, profile, cfg, role):
    data = original.copy()
    for field, curves in sorted(cfg["by_profile"].items()):
        require(field in profile, "Use measured height_cm")
        m.edit(data, t, curves.get(name, {}), profile[field] - base[field])
    return m.transfer(
        name, t, data, source, target, np.ones(3), cfg["roles"][role].get(name, {})
    )


def build():
    pins = {
        p: b.hash_file(m.HERE / p)
        for p in [
            "shared_motion.json",
            "support_ik.py",
            "support_room.py",
            "support.js",
        ]
    }
    source, bank, cfg = b.collect()
    require(set(cfg["by_profile"]) <= {"height_cm"}, "Unsupported legacy parameter")
    info = dict(
        inputs=pins,
        actions=len(bank),
        core=sorted(b.CORE),
        roles={},
        control=b.hash_file(b.DEST / "motion.json"),
    )
    variants = {}
    for role in m.ROLES:
        path = b.DEST / (role + ".glb")
        raw, g, a = b.read(path)
        require(
            sha256(raw).hexdigest()
            == json.loads((b.DEST / "motion.json").read_bytes())["roles"][role][
                "sha256"
            ],
            role,
        )
        rig, profile, surfaces, report = measure(g, a)
        if role == m.MASTER:
            base = profile
        buf = bytearray(raw)
        start = 28 + struct.unpack_from("<I", raw, 12)[0]
        evidence = {}
        variants[role] = {}
        expected = {}
        for name, clip in b.catalog(g).items():
            t, old = m.tracks(g, a, clip, b.CORE)
            grid, original, _ = bank[name]
            require(np.array_equal(t, grid), name)
            data = sync(name, t, original, source, rig, base, profile, cfg, role)
            if name in FOCUS:
                evidence[name] = {}
                variants[role][name] = {}
                for style in STYLES:
                    result, stats = correct(rig, surfaces, style, name, data)
                    evidence[name][style] = stats
                    variants[role][name][style] = {
                        n: v.ravel()
                        for (n, k), v in result.items()
                        if k == "rotation" and n.endswith(("Leg", "Foot"))
                    }
                    if style == "original":
                        dressed = result
                data = dressed
            expected[name] = data
            for ch in clip["channels"]:
                target = ch["target"]
                key = g["nodes"][target["node"]]["name"], target["path"]
                if key not in data or np.array_equal(old[key], data[key]):
                    continue
                ac = g["accessors"][clip["samplers"][ch["sampler"]]["output"]]
                view = g["bufferViews"][ac["bufferView"]]
                offset = start + view.get("byteOffset", 0)
                require(
                    not ac.get("byteOffset") and view["byteLength"] == data[key].nbytes,
                    key,
                )
                buf[offset : offset + view["byteLength"]] = data[key].tobytes()
        dest = DEST / path.name
        dest.write_bytes(buf)
        _, doc, arr = b.read(dest)
        require(doc == g, "Geometry or descriptors changed")
        for name, clip in b.catalog(doc).items():
            times, tracks = m.tracks(doc, arr, clip, b.CORE)
            require(
                np.array_equal(times, bank[name][0])
                and all(
                    np.array_equal(v, expected[name][k]) for k, v in tracks.items()
                ),
                name,
            )
        info["roles"][role] = dict(
            profile=profile, shoes=report, sha256=b.hash_file(dest)
        )
        (DEST / "acceptance" / (role + ".json")).write_text(dump(evidence))
        print(role, profile, flush=True)
    studio = (b.DEST / "studio.js").read_text(encoding="utf8")
    hook = (m.HERE / "support.js").read_text(encoding="utf-8-sig")
    studio = b.duo.replace_once(
        studio,
        " const priorVisibility=applyVisibility;",
        hook.replace("SUPPORT_DATA", dump(variants))
        + "\n const priorVisibility=applyVisibility;",
    )
    studio = b.duo.replace_once(
        studio, "  priorVisibility();", "  priorVisibility();\n  switchSupport();"
    )
    (DEST / "studio.js").write_bytes(studio.replace("828C", "828C IK").encode())
    info["player"] = b.hash_file(DEST / "studio.js")
    (DEST / "verify.cjs").write_bytes(
        (b.DEST / "verify.cjs").read_bytes().replace(b":19857/", f":{PORT}/".encode())
    )
    (DEST / "stage.json").write_text(dump(dict(port=PORT)))
    (DEST / "motion.json").write_text(dump(info))


def check(live):
    info = json.loads((DEST / "motion.json").read_bytes())
    for p, h in info["inputs"].items():
        require(b.hash_file(m.HERE / p) == h, p)
    for name, h in {
        "studio.js": info["player"],
        **{r + ".glb": v["sha256"] for r, v in info["roles"].items()},
    }.items():
        require(b.hash_file(DEST / name) == h, name)
        if live:
            with urlopen(
                URL + name.replace(".glb", "-astra_fit.glb"), timeout=30
            ) as response:
                require(sha256(response.read()).hexdigest() == h, name)
    print("Verified", URL, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for mode in ("build", "live", "serve"):
        parser.add_argument("--" + mode, action="store_true")
    args = parser.parse_args()
    if args.build:
        (DEST / "acceptance").mkdir(parents=True, exist_ok=True)
        build()
    check(args.live)
    if args.serve:
        with b.duo.base.room(DEST) as server:
            for p in [
                *b.duo.base.RESOURCES.glob("*.bin"),
                b.duo.base.RESOURCES / "original.json",
                DEST / "motion.json",
            ]:
                server.room_overrides["/" + p.name] = p
            server.serve_forever()
