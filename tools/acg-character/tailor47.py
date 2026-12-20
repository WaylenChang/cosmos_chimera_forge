"""Create and replay the Amemori sleeve study in the standard fitting room."""
import argparse
import json
import hashlib
import subprocess
import tempfile
from pathlib import Path

from tailor_idle import BASE, ROLE, SOURCE, require, sha, stage, rebuild, windows
from stage_astra22 import room

ROOT = BASE / "tailor47-room"
BAKE = BASE / "tailor47/bake"


def viewer(version=47):
    files = rebuild(45)
    raw = files["studio.js"].decode().replace("\r\n", "\n")
    native = (SOURCE / "tailor47.js").read_text(encoding="utf8")
    replacements = [
        ("updateControls=function(...args){update(...args);sync()};",
         "updateControls=function(...args){update(...args);sync();sleeveCycle47.sync()};"),
        ("   restDrape();", """   if(view.clip?.name===sleeveCycle47.name){
    for(let f=0;f<2;f++)sleeveCycle47.apply(view,silk[f],key,f);
   }else restDrape();"""),
        ("const idle=view.clip?.name==='chr_idle';",
         "const idle=['chr_idle',sleeveCycle47.name].includes(view.clip?.name);"),
        ("if(view.clip?.name==='chr_idle'&&Math.floor(i%sheet/stride)>=10)continue;",
         "if(['chr_idle',sleeveCycle47.name].includes(view.clip?.name)&&Math.floor(i%sheet/stride)>=10)continue;"),
        ("服裝候選 45 · Idle", f"服裝候選 {version} · 袖擺"),
        ("const label=!id?'靜態'", "const label=id===sleeveCycle47.name?'T-pose ↔ 待機':!id?'靜態'"),
    ]
    for old, new in replacements:
        require(raw.count(old) == 1, old)
        raw = raw.replace(old, new)
    files["studio.js"] = windows(raw + "\n" + native)
    return files


def solver(version=47):
    from tailor46 import build
    files = build()
    with tempfile.TemporaryDirectory() as tmp:
        names = ("studio.js", "audit.js", "audit.cjs")
        for name in names:
            Path(tmp, name).write_bytes(files[name].replace(b"\r\n", b"\n"))
        for number in range(47, version + 1):
            patch = (SOURCE / f"tailor{number}.patch").read_text(encoding="utf8")
            subprocess.run(["git", "-c", "core.autocrlf=false", "apply", "--no-index", "-"],
                           input=patch.encode(), cwd=tmp, check=True)
        for name in names:
            files[name] = windows(Path(tmp, name).read_text(encoding="utf8"))
    return files


def check(folder, version=47):
    receipt = json.loads((folder / "served.json").read_bytes())
    require(receipt[ROLE + "-astra_fit.glb"] == sha(folder.parent / (ROLE + ".glb")) and
            receipt["studio.js"] == sha(folder.parent / "studio.js"), "Unmatched capture")
    for style in ("original", "alternate"):
        metadata = json.loads((folder / f"{style}.json").read_bytes())
        require(metadata["role"] == ROLE and metadata["style"] == style and
                len(metadata["bones"]) == 276, "Wrong rig")
        require([p[0] for p in metadata["order"]] == ["Right", "Right", "Left", "Left"],
                "Panel order drift")
        require((folder / f"{style}.bin").stat().st_size == 186 * 4 * 2337 * 12, "Incomplete bake")
        rows = [json.loads(line) for line in (folder / f"{style}.jsonl").read_bytes().splitlines()]
        require([r["frame"] for r in rows] == list(range(186)), "Incomplete timeline")
        for key in ("area", "hem", "rim", "width"):
            def measure(row):
                sample = row["data"]
                require(len(sample) == 4 and all(p["count"] == 3120 for p in sample), "Topology")
                if key == "area":
                    return [sample[i][key] + sample[i+1][key] for i in (0, 2)]
                return [p[key] for p in sample]
            ref = measure(rows[0])
            worst = max(abs(x/y-1) for row in rows for x,y in zip(measure(row), ref, strict=True))
            print(style, key, round(worst * 100, 5), "%")
            require(worst < .001, key + " drift")
        if version >= 53:
            # Measure the actual centre of the two faces in world space.
            for first in (0, 2):
                for lo, hi, direction in ((18, 78, 1), (108, 168, -1)):
                    crossings = []
                    for band in range(4):
                        def sample(i, key):
                            pair = rows[i]["data"][first:first+2]
                            return sum(p[key][band] for p in pair) / 2

                        def distance(i):
                            return (sample(i, "band")**2 + sample(i, "bandZ")**2)**.5

                        near = min(range(lo, hi+1), key=distance)
                        require(distance(near) < .001, f"Missed plumb line at {near}")
                        peak = max(range(lo, hi+1), key=lambda i: sample(i, "band"))
                        require(direction * (peak - near) > 0, "Bend and alignment order")
                        crossings.append(near)
                        reverse = max(direction * (sample(i+1, "bandY") - sample(i, "bandY"))
                                      for i in range(lo, hi))
                        require(reverse < .0001, f"Vertical rebound in band {band}")
                    print(style, first, lo, "plumb frames from tip to arm", crossings)
                    require(all(direction * (b-a) > 0 for a, b in zip(crossings, crossings[1:])),
                            "Plumb alignment order")
        if version >= 52:
            # Average both faces to track the cuff centreline, independent of thickness.
            for first in (0, 2):
                peaks = []
                for band in range(4):
                    def inward(i):
                        pair = rows[i]["data"][first:first+2]
                        return sum(p["band"][band] for p in pair) / 2
                    peaks.append(max(range(18, 79), key=inward))
                print(style, first, "peak inward frames from tip to arm", peaks)
                require(all(a < b for a, b in zip(peaks, peaks[1:])), "Fold order")
        if version >= 51:
            # Test the free hem in world coordinates, independent of wrist travel.
            for panel in range(4):
                heights = [r["data"][panel]["heights"] for r in rows]
                require(all(len(h) == 51 for h in heights), "Incomplete free hem")
                for start, end, sign in ((18, 78, 1), (108, 168, -1)):
                    travel = sign * (heights[start][-1] - heights[end][-1])
                    require(travel > .03, f"Insufficient tip travel from {start}")
                    reverse = max(sign * (b - a) for i in range(start, end)
                                  for a, b in zip(heights[i], heights[i+1], strict=True))
                    require(reverse < 1e-6, f"Hem reversed at panel {panel} from {start}")
                if panel % 2 == 0:
                    print(style, panel, "world tip height mm",
                          [round(heights[i][-1] * 1000, 2) for i in (18, 48, 78, 93, 138, 168)])
        if version >= 50:
            # The corner must stay below the cuff throughout both reversals.
            for row in rows:
                for panel in row["data"]:
                    require(panel["tipDrop"] > .16, f"Raised sleeve corner at {row['frame']}")
            print(style, "tip drop mm at T / midway / idle / return",
                  [[round(p["tipDrop"]*1000, 1) for p in rows[i]["data"][::2]]
                   for i in (0, 48, 93, 138)])
        if version >= 49:
            for i in range(33, 154):
                for panel in rows[i]["data"]:
                    require(panel["inward"] > abs(panel["rear"]), f"Fold direction at {i}")
            print(style, "idle inward/rear mm",
                  [(round(p["inward"]*1000, 1), round(p["rear"]*1000, 1))
                   for p in rows[93]["data"][::2]])
        for r in rows:
            if r["contact"]:
                print(r["frame"], [len(hits) for hits in r["contact"]])


def serve(version=47):
    expected = viewer(version)
    for name in ("studio.js", ROLE + ".glb"):
        require(sha(ROOT / name) == hashlib.sha256(expected[name]).hexdigest(), "Stale room " + name)
    check(BAKE, version)
    with room(ROOT) as server:
        for name in ("original.bin", "alternate.bin", "original.json"):
            server.room_overrides["/" + name] = BAKE / name
        server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", action="store_true")
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--solver", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--version", type=int, choices=(47, 48, 49, 50, 51, 52, 53), default=47)
    args = parser.parse_args()
    if args.version == 48:
        ROOT, BAKE = BASE / "tailor48-room", BASE / "tailor48b/bake"
    elif args.version == 49:
        ROOT, BAKE = BASE / "tailor49-room", BASE / "tailor49/bake"
    elif args.version == 50:
        ROOT, BAKE = BASE / "tailor50-room", BASE / "tailor50/bake"
    elif args.version == 51:
        ROOT, BAKE = BASE / "tailor51-room", BASE / "tailor51/bake"
    elif args.version == 52:
        ROOT, BAKE = BASE / "tailor52-room", BASE / "tailor52/final"
    elif args.version == 53:
        ROOT, BAKE = BASE / "tailor53-room", BASE / "tailor53/final"
    if args.solver:
        require(args.port is not None, "Supply a new loopback port")
        stage(solver(args.version), args.solver, args.port)
    if args.check:
        check(args.check, args.version)
    if args.stage:
        stage(viewer(args.version), ROOT, {47: 18391, 48: 18393, 49: 18396, 50: 18398, 51: 18400, 52: 18402, 53: 18404}[args.version])
    if args.serve:
        serve(args.version)
