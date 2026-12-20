"""Rebuild and check the controlled Amemori arm cycle."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from tailor_idle import BASE, SOURCE, ROLE, rebuild, require, sha, stage, windows

STUDIO = "12b149fa979b69f46a88d65e102b39bbfc0060add422f440e27430053edbc976"


def build():
    files = rebuild(45)
    with tempfile.TemporaryDirectory() as tmp:
        names = ("studio.js", "audit.js", "audit.cjs")
        for name in names:
            Path(tmp, name).write_bytes(files[name].replace(b"\r\n", b"\n"))
        subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--no-index", "-"],
                       input=(SOURCE / "tailor46.patch").read_bytes().replace(b"\r\n", b"\n"),
                       cwd=tmp, check=True)
        for name in names:
            files[name] = windows(Path(tmp, name).read_text(encoding="utf8"))
    require(hashlib.sha256(files["studio.js"].replace(b"\r\n", b"\n")).hexdigest() == STUDIO,
            "Unexpected study code")
    return files


def check(folder, files):
    room = folder.parent
    script = room / "studio.js"
    require(script.read_text(encoding="utf8") == files["studio.js"].decode().replace("\r\n", "\n"),
            "Wrong studio")
    model = hashlib.sha256(files[ROLE + ".glb"]).hexdigest()
    require(json.loads((folder / "served.json").read_bytes()) ==
            {"studio.js": sha(script), ROLE + "-astra_fit.glb": model}, "Wrong served inputs")
    rows = [json.loads(line) for line in (folder / "frames.jsonl").read_bytes().splitlines()]
    require([r["frame"] for r in rows] == list(range(186)), "Missing frames")
    values = dict(area=[], hem=[], rim=[], width=[])
    for i, row in enumerate(rows):
        for view in ("front", "rear"):
            require((folder / f"{view}{i}.jpg").stat().st_size > 1000, "Missing view")
        if row["contact"] is not None:
            print("Body, hand, bottoms pairs", i, [len(q) for q in row["contact"]])
        require([q["side"] for q in row["data"]] == ["Right", "Right", "Left", "Left"],
                "Unexpected panel order")
        for side in ("Right", "Left"):
            pair = [q for q in row["data"] if q["side"] == side]
            require(len(pair) == 2 and all(q["count"] == 3120 for q in pair), "Topology drift")
            values["area"].append(sum(q["area"] for q in pair) * 10000)
            for k in ("hem", "rim", "width"):
                values[k].extend(q[k] * 1000 for q in pair)
    for k, a in values.items():
        print(k, round(min(a), 4), round(max(a), 4))
        if k == "rim":
            # Each panel has its own cut. Match a rail to itself across time.
            require(all(abs(v / a[i % 4] - 1) < .001 for i, v in enumerate(a)), "Rim drift")
        elif k != "width":
            require(all(abs(v / a[0] - 1) < .001 for v in a), f"{k} drift")
    require(rows[0]["a"] == rows[-1]["a"] == 0 and rows[93]["a"] == 1, "Wrong pose")


def encode(folder):
    target = folder / "sleeves.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-framerate", "30", "-i", "front%d.jpg",
                    "-framerate", "30", "-i", "rear%d.jpg", "-filter_complex", "hstack=inputs=2",
                    "-frames:v", "186", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", target.name], cwd=folder, check=True)
    shutil.copyfile(SOURCE / "tailor46.html", folder / "review.html")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--capture", type=Path)
    parser.add_argument("--encode", action="store_true")
    args = parser.parse_args()
    files = build()
    if args.stage:
        require(args.port and not args.capture and not args.encode, "Use a fresh room and port")
        stage(files, args.stage, args.port)
    else:
        folder = args.capture or BASE / "tailor46/loop"
        check(folder, files)
        if args.encode:
            encode(folder)

