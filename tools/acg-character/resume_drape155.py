"""Recover the mining study, verify its evidence and optionally re-sample it."""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
from urllib.request import urlopen
import numpy as np

from resume_drape152 import HERE, ROOT, GLB, check_receipt, digest, require

PINS = json.loads((HERE / "cloth155_pins.json").read_bytes())
ROOM = ROOT / "rain82drape155"
ARCHIVE = ("settle", "cycleSlip", "armsSettle")


def tip_offset(grid, height):
    """Horizontal distance to the bisector of the two hems at one world height."""
    result = []
    for left in (0, 2):
        shell = grid[left : left + 2].mean(axis=0)
        tip = shell[-1, -1]
        offsets = []
        for edge in (shell[::-1, -1], shell[-1, ::-1]):
            above = np.flatnonzero(edge[:, 1] >= tip[1] + height)
            if not len(above):
                raise ValueError("Border does not reach the reference height")
            k = above[0]
            a, b = edge[k - 1 : k + 1]
            t = (tip[1] + height - a[1]) / (b[1] - a[1])
            offsets.append((tip - (a + t * (b - a)))[[0, 2]])
        result.append(np.mean(offsets, axis=0))
    return np.array(result)


def turns_from_row_three(raw):
    """Return angles centered on rows 3..39, including both tangents at row 7."""
    edges = np.diff(raw[:, :, 2:, 28:], axis=2)
    lengths = np.linalg.norm(edges, axis=-1, keepdims=True)
    require(
        np.isfinite(lengths).all() and np.all(lengths > 1e-10),
        "Degenerate or invalid sleeve segment",
    )
    tangents = edges / lengths
    return np.degrees(
        np.arccos(np.clip((tangents[:, :, 1:] * tangents[:, :, :-1]).sum(-1), -1, 1))
    )


def captures(stem):
    if stem == "settle":
        return ARCHIVE
    require(
        re.fullmatch("[a-z][a-z0-9_]{0,47}", stem) is not None,
        "Use a lowercase capture name",
    )
    return stem, "cycle" + stem.capitalize(), "arms" + stem.capitalize()


def archive(version, root=ROOT):
    folder = root / f"rain82drape{version}"
    require(digest(folder / "amemori_sumiha.glb") == GLB, f"Model drift in {folder}")
    pins = PINS[str(version)]
    for name, expected in pins.items():
        path = folder / name
        require(digest(path) == expected, f"Archived file changed: {path}")
        if path.name == "result.json":
            check_receipt(path.parent, pins["studio.js"])


def capture(stem, port):
    names = captures(stem)
    require(
        stem != "settle" and all(not (ROOM / n).exists() for n in names),
        "Choose an unused batch name",
    )
    require(0 < port < 65536, "Invalid CDP port")
    with urlopen(f"http://127.0.0.1:{port}/json/version", timeout=5) as response:
        require(
            "webSocketDebuggerUrl" in json.load(response),
            "Expected an existing CDP session",
        )
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("FAST", "DENSE", "SLEEVE", "CYCLE") and not k.startswith("BASE")
    }
    for name, flag in zip(names, (None, "CYCLE", "SLEEVE"), strict=True):
        child = dict(env, ROOM_CDP_PORT=str(port), OUT=name)
        if flag:
            child[flag] = "1"
        print("Capturing", name, flush=True)
        subprocess.run(
            ["node", ROOM / "verify.cjs", "detail"], env=child, check=True, timeout=480
        )
        check_receipt(ROOM / name, PINS["155"]["studio.js"])


def check(stem, live):
    cmd = [sys.executable, "-B", HERE / "check_drape155.py", stem]
    subprocess.run(cmd + (["--live"] if live else []), check=True)


def views(stem):
    """Pair unchanged camera images by step. Never replace a prior gallery."""
    hold, stroke, _ = captures(stem)
    target = ROOM / hold / "matched.html"
    parts = [
        """<!doctype html><html lang="en"><meta charset="utf-8"><title>Mining sleeves</title>
    <style>body{background:#18191c;color:white;font:16px system-ui;max-width:820px;margin:auto}
    h1{position:sticky;top:0;background:#18191c;padding:12px}img{width:49%}summary{cursor:pointer;padding:12px}</style>
    <h1>154 control / 155 replay</h1><p>Left and right columns show the same camera and step. The actor stops at step 18 only in the hold.</p>"""
    ]
    for title, source, name in (
        ("Hold", "settle", hold),
        ("Stroke", "cycleSlip", stroke),
    ):
        pair = [
            json.loads((folder / "result.json").read_bytes())["pictures"]
            for folder in (ROOT / "rain82drape154" / source, ROOM / name)
        ]
        require(pair[0].keys() == pair[1].keys(), "Mismatched camera times")
        parts.append(f"<h2>{title}</h2>")
        for step in sorted(pair[0], key=int):
            opened = " open" if title == "Hold" and step == "60" else ""
            parts.append(f"<details{opened}><summary>Step {int(step)}</summary>")
            for i, label in (
                (11, "Fixed front"),
                (12, "Fixed side A"),
                (13, "Fixed side B"),
                (14, "Fixed rear"),
                (7, "Oblique A"),
                (10, "Oblique B"),
                (0, "Dressed"),
                (1, "Right opening"),
                (2, "Left opening"),
                (3, "Right profile A"),
                (5, "Right profile B"),
                (4, "Left profile A"),
                (6, "Left profile B"),
            ):
                if title == "Stroke" and i > 2:
                    continue
                parts.append(f"<h3>{label}</h3>")
                for frames in pair:
                    url = frames[step][i]
                    raw = base64.b64decode(
                        url.removeprefix("data:image/jpeg;base64,"), validate=True
                    )
                    require(
                        raw.startswith(b"\xff\xd8") and raw.endswith(b"\xff\xd9"),
                        "Invalid JPEG",
                    )
                    parts.append(f'<img alt="{label}" src="{url}">')
            parts.append("</details>")
    with target.open("x", encoding="utf8") as out:
        out.write("".join(parts) + "</html>")
    print("Inspect matched views:", target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--history", action="store_true", help="Include studies 152 and 153"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--live", action="store_true", help="Compare both served files to disk"
    )
    mode.add_argument(
        "--serve",
        action="store_true",
        help="Serve the verified room without rebuilding",
    )
    mode.add_argument(
        "--capture",
        metavar="STEM",
        help="Replay on an existing dedicated Chrome session",
    )
    mode.add_argument(
        "--views",
        metavar="STEM",
        help="Verify a batch and write its matched gallery once",
    )
    parser.add_argument("--cdp", type=int)
    args = parser.parse_args()
    if bool(args.capture) != (args.cdp is not None):
        parser.error("Use --capture and --cdp together")
    if args.history:
        from resume_drape152 import verify_room

        verify_room("drape152")
        archive(153)
        for v in (153, 154):
            subprocess.run(
                [sys.executable, "-B", HERE / f"check_drape{v}.py"], check=True
            )
    for v in (154, 155):
        archive(v)
    check("settle", args.live or bool(args.capture))
    print(
        "Stored samples verified. Inspect impact, recoil and rest in",
        ROOM / "review.html",
        flush=True,
    )
    if args.capture:
        capture(args.capture, args.cdp)
    stem = args.capture or args.views
    if stem:
        if stem != "settle":
            check(stem, bool(args.capture))
        views(stem)
    if args.serve:
        import wasm97

        wasm97.DST = ROOM
        wasm97.serve()


if __name__ == "__main__":
    main()
