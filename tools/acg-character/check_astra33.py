"""Verify the local Review33 archive, stage a fresh replay or inspect its outputs."""
import argparse
import math
import re
import shutil
from pathlib import Path

from check_astra22 import ROOT, ROLES, load, require, sha
from check_astra28 import BASE, CONTROL, RAIN, digest

SNAPSHOT = ROOT / "docs/pipeline/characters/astra33-evidence.json"
STYLES = ("original", "alternate")
PACK = ("Pack_shell", "Rucksack", "Rucksack")
HOOD = ("hair", "phones", "hairPhones")


def poses():
    for role in ROLES:
        for style in STYLES:
            clips = ["idle", "run"]
            if (role, style) == ("roen", "original"):
                clips.extend(["walk", "getup"])
            for clip in clips:
                yield role, style, clip


def hood_keys():
    return {f"{r}-{s}-{c}-{i}" for r, s, c in poses() if r == "roen"
            for i in range(4 if s == "original" else 1)}


def hood(rows):
    require(set(rows) == hood_keys(), "Incomplete hood sample ledger")
    for key, row in rows.items():
        require(set(row) == set(HOOD) and all(type(v) is int and v == 0 for v in row.values()),
                f"Invalid or intersecting hood sample {key}: {row}")


def lift(rows, fps):
    require(len(rows) == 3 * fps + 1, f"Missing {fps} Hz lift rows")
    for i, row in enumerate(rows):
        require(len(row) == 14 and all(type(x) in (int, float) and math.isfinite(x) for x in row),
                f"Invalid lift sample {i}")
        t = i / fps
        phase = min(1, max(0, min(t - .25, 2.4 - t) / .9))
        require(abs(row[0] - t) < 1e-8 and abs(row[1] - .66 * (1 - math.cos(math.pi * phase))) < 1e-8,
                f"Wrong lift clock or angle at {i}")
    def mm(i, j, start):
        return math.dist(rows[i][start:start+3], rows[j][start:start+3]) * 1000
    tips = (2, 8)
    residual = [mm(0, -1, k) for k in tips]
    print(f"{fps} Hz start-to-end tip distance (mm):", *(round(v, 2) for v in residual))
    # The 2.65 s symmetry point maps to a half-frame at 30 Hz.
    if fps == 60:
        lag = [max(mm(i, 159-i, k) for i in range(16, 69)) for k in tips]
        require(min(lag) > 1e-5, "Missing tip history at matched lift angles")
        print("Peak paired tip separation (mm):", *(round(v, 2) for v in lag))


def receipt(folder, studio):
    files = load(CONTROL)["files"]
    expected = {"studio.js": studio}
    require(sha(folder / "studio.js") == studio, f"{folder.name} script drift")
    for role in ROLES:
        model = role + ".glb"
        expected[role + "-astra_fit.glb"] = files["review25/" + model]
        require(sha(folder / model) == files["review25/" + model], f"{folder.name}/{model} drift")
    require(load(folder / "served.json") == expected, f"{folder.name} incomplete or stale served.json")


def check_pose(data, role, style, clip):
    label = f"{role}-{style}-{clip}"
    require((data["style"], data["clip"]) == (style, clip), label)
    require([r["pack"] for r in data["ledger"]] == [style, "off"], label + " pack order")
    for row in data["ledger"]:
        names = set(row["meshes"])
        studio = {n for n in names if n.startswith("Studio_")}
        allowed = {"Studio_hat"} if role == RAIN and style == "alternate" else set()
        require("Fitting_surface" in names and studio == allowed,
                label + " body or default-off layers")
        require((PACK[ROLES.index(role)] in names) == (row["pack"] != "off"), label + " pack visibility")
        if role == RAIN:
            require(row["bounds"] and "Draped_silk" in names, label + " sleeve missing")


def diagnostics(folder):
    for role, style, clip in poses():
        prefix = f"{role}-{style}-{clip}"
        check_pose(load(folder / (prefix + ".json")), role, style, clip)
        for pack in (style, "off"):
            tags = ["front", "rear", "side"]
            if pack == "off":
                tags.append("top")
            if role == RAIN:
                tags.extend(["sleeves", "drape", "low", "wrist"])
            for tag in tags:
                jpeg(folder / f"{prefix}-{pack}-{tag}.jpg")
    for fps in (30, 60):
        lift(load(folder / f"lift{fps}.json"), fps)
    for i in range(91):
        jpeg(folder / f"frame{i}.jpg")
    require({p.stem for p in folder.glob("roen-*.mesh")} == hood_keys(), "Unexpected hood mesh set")
    hood(load(folder / "hood32.json"))


def jpeg(path):
    data = path.read_bytes()
    require(data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9"), f"Broken JPEG {path}")


def archive_files(group):
    for path in (BASE / group).iterdir():
        if path.suffix in (".jpg", ".json", ".mesh", ".html", ".mp4", ".cjs", ".js"):
            if path.name not in ("quick.cjs", "list.cjs"):
                yield path.relative_to(BASE).as_posix()


def audit(replay=None):
    snapshot = load(SNAPSHOT)
    source = BASE / "review33"
    for name, studio in snapshot["studios"].items():
        receipt(BASE / name, studio)
    for group, expected in snapshot["evidence"].items():
        require(digest(BASE, archive_files(group)) == expected, f"Evidence drift in {group}")
    folder = source if replay is None else replay
    if replay is None:
        print("Review32 control")
        lift(load(source / "control/lift30.json"), 30)
    else:
        require(folder.resolve() != source.resolve(), "Replay must be separate from the archive")
        receipt(folder, snapshot["studios"]["review33"])
        require(sha(folder / "probe32.js") == sha(source / "probe32.js"), "Replay probe drift")
        for fps in (30, 60):
            file = f"lift{fps}.json"
            require(load(folder / file) == load(source / file), f"Numeric replay drift in {file}")
    print("Review33")
    diagnostics(folder)
    print("14 outfit/clip records, 91 lift frames and 18 hood records checked. Visual review remains open.")


def stage(name, port):
    require(re.fullmatch(r"[A-Za-z0-9_-]+", name) and 1024 <= port <= 65535, "Invalid sibling or port")
    source, dest = BASE / "review33", BASE / name
    runner = (source / "verify.cjs").read_text(encoding="utf8")
    old = "http://127.0.0.1:18363/"
    require(runner.count(old) == 1, "Unexpected room route")
    dest.mkdir()
    for filename in ("studio.js", "probe32.js", *(r + ".glb" for r in ROLES)):
        shutil.copyfile(source / filename, dest / filename)
    (dest / "stage.json").write_text('{"port":%d}' % port, encoding="utf8")
    (dest / "verify.cjs").write_text(runner.replace(old, f"http://127.0.0.1:{port}/"), encoding="utf8")
    print(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--stage", metavar="SIBLING")
    group.add_argument("--replay", type=Path)
    parser.add_argument("--port", type=int)
    args = parser.parse_args()
    if bool(args.stage) != (args.port is not None):
        parser.error("Use --stage and --port together")
    try:
        audit(args.replay)
        if args.stage:
            stage(args.stage, args.port)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
