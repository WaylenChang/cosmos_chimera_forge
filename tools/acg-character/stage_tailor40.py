"""Stage Tailor 40 and check matched walking and running replays."""
import argparse
import hashlib
import json
import math
from statistics import mean
import subprocess
import tempfile
from pathlib import Path

import stage_tailor39
from stage_tailor35 import require, stage, windows

STUDIO = "6492e50143fefd35df7b95b81de261597a8035174baf5f32acca519603516811"


def rebuild():
    files = stage_tailor39.rebuild()
    names = ("studio.js", "audit.js", "audit.cjs")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in names:
            (root / name).write_bytes(files[name].replace(b"\r\n", b"\n"))
        patch = Path(__file__).with_name("tailor40.patch")
        subprocess.run(["git", "apply", "--no-index", "-"], cwd=root, check=True,
                       input=patch.read_bytes().replace(b"\r\n", b"\n"))
        for name in names:
            files[name] = windows((root / name).read_text(encoding="utf8"))
    require(hashlib.sha256(files["studio.js"]).hexdigest() == STUDIO, "Tailor 40 drift")
    return files


def check(directory):
    def rows(folder, digest):
        path = directory / folder
        receipt = json.loads((path / "served.json").read_bytes())
        require(receipt["studio.js"] == digest, "Wrong studio in " + folder)
        return [json.loads(line) for line in (path / "rows.jsonl").read_bytes().splitlines()]

    def index(records):
        result = {(r["fps"], r["style"], r["clip"]): r for r in records}
        expected = {(hz, style, clip) for hz in (30, 60)
                    for style in ("original", "alternate") for clip in ("chr_idle", "chr_walk", "chr_run")}
        require(set(result) == expected and len(records) == len(expected), "Missing or duplicate rows")
        return result

    records = index(rows("review30", STUDIO) + rows("review60", STUDIO))
    for key, row in records.items():
        require(row["role"] == "amemori_sumiha", "Unexpected role")
        require(len(row["rims"]) == row["step"] + 1 and
                all(len(pair) == 2 for pair in row["rims"]), "Missing sleeve poses")
        rims = [rim for pair in row["rims"] for rim in pair]
        all_rims = rims + [rim for pair in row["hold"] for rim in pair]
        require(all(not rim["crosses"] for rim in all_rims), f"Rim crosses itself at {key}")
        require(all(len(m["lengths"]) == 10 for m in all_rims), "Incomplete length sample")
        intervals = [v for rim in all_rims for v in rim["lengths"]]
        require(all(abs(live / sewn - 1) < .001 and worst < .001
                    for sewn, live, worst in intervals), f"Fold length drift at {key}")
        print("Peak interval change (%)", round(100 * max(v[2] for v in intervals), 4))
        require(all(rim["seam"] < .01 and rim["angle"] < .01 and
                    rim["error"] < .01 and rim["min"] > 0 for rim in all_rims), f"Seam or rim drift: {key}")
        require(not row["contacts"] and len(row["fit"]) == 6 and
                all(not f["results"] for f in row["fit"]), f"Wrist contact at {key}")
        require(len(row["hold"]) == 2 * key[0], "Incomplete hold")
        require(row["tail"] < 3 / key[0], "Persistent motion after stop")
        drop = [-m["hem"][2][1] for m in rims]
        reach = [math.hypot(m["hem"][-1][0], m["hem"][-1][2]) for m in rims]
        require(min(drop) > 0, "Mid-panel flipped above wrist")
        print(*key, len(row["rims"]), "poses, mean horizontal tip reach, mean panel drop, "
              "last-quarter peak step (mm)", round(mean(reach), 1), round(mean(drop), 1),
              round(row["tail"], 4))
        if key[0] == 30:
            fine = records[60, *key[1:]]["rims"]
            require(len(fine) == 2 * len(row["rims"]) - 1, "Mismatched clocks")
            errors = [math.dist(p, q) for coarse, high in zip(row["rims"], fine[::2])
                      for a, b in zip(coarse, high) for p, q in zip(a["hem"], b["hem"])]
            print("Matched 30/60 Hz hem distances (mean, max mm)",
                  round(mean(errors), 2), round(max(errors), 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--port", type=int)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if (args.stage is None) != (args.port is None):
        parser.error("Supply --stage and --port together")
    files = rebuild()
    if args.stage:
        stage(files, args.stage, args.port)
    if args.check:
        check(args.check)
    print("Verified Tailor 40")
