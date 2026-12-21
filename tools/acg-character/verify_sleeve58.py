"""Replay the frozen Amemori handoff without building, serving or launching Chrome."""

import argparse
import hashlib
import json
import subprocess

import numpy as np

import tailor56 as control
from tailor58 import BASE, CACHE, PREV, SPAN, measure, total
from check_astra22 import ROOT, require, sha

TOOLS = ROOT / "tools/acg-character"
ROOM = BASE / "tailor58q-room"
REVIEW = BASE / "review58q1ba2gnvb"
PRIOR = BASE / "review57paifpnzkx"
PORT = 18456


def pinned(path, digest):
    require(path.is_file() and sha(path) == digest, f"Restore matching input: {path}")
    return json.loads(path.read_bytes()) if path.suffix == ".json" else path


def grid(path, frames):
    require(path.stat().st_size == frames * np.prod(SPAN) * 4, str(path))
    data = np.fromfile(path, "<f4").reshape(frames, *SPAN).astype(float)
    require(np.isfinite(data).all(), f"Nonfinite grid: {path}")
    return data


def dimensions(run, source, rest):
    require(
        run.shape == (88, *SPAN) and source.shape == (22, *SPAN),
        "Cloth and clip clocks",
    )
    paths = np.stack([measure(frame)[:, :3] for frame in source])
    expected = np.stack(
        [
            (1 - u) * frame + u * paths[(i + 1) % 22]
            for i, frame in enumerate(paths)
            for u in (0, 0.25, 0.5, 0.75)
        ]
    )
    actual = np.stack([measure(frame)[:, :3] for frame in run])
    require(np.max(abs(actual - expected)) < 1e-6, "Loaded hem or rim changed")
    require(
        np.max(abs(total(run) / total(rest) - 1)) < 1e-5, "Whole sleeve area changed"
    )
    return expected


def capture(rows, targets):
    control.validate_capture(rows)
    for row in rows:
        label = f"{row['clip']} {row['style']} {row['i']}"
        require(row.get("self") == [0, 0], "Missing or failed self-contact: " + label)
        if row["clip"] == "run":
            goal = targets[row["style"]][round(4 * row["i"]), :, 1:3].ravel()
            rims = [q["rim"] for q in row["data"]]
            require(np.allclose(rims, goal, rtol=0, atol=1e-6), "Mounted rim: " + label)
    for i in range(0, len(rows), 24):
        for first, again in zip(rows[i : i + 8], rows[i + 16 : i + 24], strict=True):
            for a, b in zip(first["data"], again["data"], strict=True):
                for key in ("rim", "hem", "height", "width"):
                    require(
                        np.allclose(a[key], b[key], rtol=0, atol=1e-6),
                        "Remount: " + key,
                    )


def verify(live=False):
    receipt = pinned(
        REVIEW / "served.json",
        "9bc0b3e59242a43c43d168a680b661f51947d1e30895d3c4ef1abebf02aaea9c",
    )
    previous = pinned(
        PRIOR / "served.json",
        "50daa26f434eba463e3ee3da8070825db46a6dbcec36355f63907078e344aa9d",
    )
    current = pinned(
        REVIEW / "live.json",
        "1dae97881ccb34b5cc08534cb3a42eb2d61626eec872c1a574126f2e3251de5b",
    )
    archived = pinned(
        PRIOR / "combined.json",
        "f32566773f3b40848e00cd5cafa185b7eaf09059115e959ffe680b9dd36a77d0",
    )
    pinned(
        REVIEW / "review.cjs",
        "35d6c71ff73cafa19fd52afbd2e245d00e57066e0afb935843981fc308ed980f",
    )
    require(
        json.loads((ROOM / "stage.json").read_bytes())["port"] == PORT, "Wrong port"
    )
    require(receipt.keys() == previous.keys() == control.routes().keys(), "Route scope")
    for route, digest in receipt.items():
        source = control.routes()[route]
        if source.parent == control.ROOT:
            pinned(PREV / source.name, previous[route])
        path = ROOM / source.name if source.parent == control.ROOT else source
        pinned(path, digest)
        if route != "studio.js" and not route.startswith("chr_run"):
            require(digest == previous[route], "Unexpected transfer: " + route)
        if live:
            require(
                control.live_digest(route, PORT) == digest, "Served drift: " + route
            )
    require(
        (ROOM / "studio.js").read_bytes()
        == (PREV / "studio.js").read_bytes().replace(b" 57", b" 58", 1),
        "Unexpected player or motion edit",
    )
    for name in ("tension56.js", "skirt56.js"):
        require(
            (TOOLS / name).read_text(encoding="utf8").strip()
            in (ROOM / "studio.js").read_text(encoding="utf8"),
            name,
        )
    paint = json.loads(
        (ROOT / "docs/pipeline/characters/paint-release.json").read_bytes()
    )
    release = BASE / "release-paint-20261220"
    for role in ("amemori_sumiha", "roen", "yeh_chengxi"):
        digest = paint[role + "-astra_fit.glb"]
        for folder in (release, ROOM, PREV):
            pinned(folder / (role + ".glb"), digest)
    pinned(release / "studio.js", paint["releaseStudio"])
    old = json.loads((TOOLS / "tailor56-evidence.json").read_bytes())
    for key in (
        "tailor56g-room/review.cjs",
        "tailor56g-room/chr_run-original.bin",
        "tailor56g-room/chr_run-alternate.bin",
    ):
        pinned(BASE / key, old[key])
    poses = sorted(
        CACHE / f"run-{style}-{i}.npz"
        for style in ("original", "alternate")
        for i in range(22)
    )
    digest = hashlib.sha256(b"".join(bytes.fromhex(sha(p)) for p in poses)).hexdigest()
    require(
        digest == "b02de2388931723b3f2974d5492bbf142712092c69ee5efa2339a578075a50cd",
        "Run pose cache drift",
    )
    targets = {}
    for style in ("original", "alternate"):
        name = f"chr_run-{style}.bin"
        rest = (
            np.fromfile(
                BASE / f"tailor53/final/{style}.bin", "<f4", count=np.prod(SPAN)
            )
            .reshape(SPAN)
            .astype(float)
        )
        targets[style] = dimensions(
            grid(ROOM / name, 88), grid(control.ROOT / name, 22), rest
        )
    control.validate_capture(current, run_only=True)
    control.validate_capture(archived)
    capture(current + archived[24:], targets)
    print(
        "58q run + archived 57p idle/walk: 72 records, 48 external screens. Live routes:",
        11 if live else "unchecked",
        flush=True,
    )
    for script in ("check_tension56.cjs", "check58.cjs"):
        subprocess.run(["node", TOOLS / script, ROOM], check=True)
    print("Frozen evidence passed. No fresh browser capture or visual approval.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Also match all routes on the existing 58q server",
    )
    verify(parser.parse_args().live)
