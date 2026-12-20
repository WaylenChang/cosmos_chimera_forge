"""Stage Tailor 38 and check matched walking and running replays."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

import stage_tailor37
from stage_tailor35 import require, stage, windows

STUDIO = "3afd7e41ea7cfd5890544c7e79758ac2d634b2d323c4548feae158553577cb75"


def rebuild():
    files = stage_tailor37.rebuild()
    names = ("studio.js", "audit.js", "audit.cjs")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in names:
            (root / name).write_bytes(files[name].replace(b"\r\n", b"\n"))
        patch = Path(__file__).with_name("tailor38.patch")
        subprocess.run(["git", "apply", "--no-index", "-"], cwd=root, check=True,
                       input=patch.read_bytes().replace(b"\r\n", b"\n"))
        for name in names:
            files[name] = windows((root / name).read_text(encoding="utf8"))
    require(hashlib.sha256(files["studio.js"]).hexdigest() == STUDIO, "Tailor 38 drift")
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
                    for style in ("original", "alternate") for clip in ("chr_walk", "chr_run")}
        require(set(result) == expected and len(records) == len(expected), "Missing or duplicate rows")
        return result

    records = index(rows("run30", STUDIO) + rows("run60", STUDIO))
    for key, row in records.items():
        require(row["role"] == "amemori_sumiha", "Unexpected role")
        require(len(row["rims"]) == row["step"] + 1 and
                all(len(pair) == 2 for pair in row["rims"]), "Missing sleeve poses")
        rims = [rim for pair in row["rims"] for rim in pair]
        require(all(rim["seam"] < .01 and rim["angle"] < .01 and
                    rim["error"] < .01 and rim["min"] > 0 for rim in rims), f"Seam or rim drift: {key}")
        require(not row["contacts"] and len(row["fit"]) == 6 and
                all(not f["results"] for f in row["fit"]), f"Wrist contact at {key}")
        print(*key, len(row["rims"]), "poses", "max angle (deg)",
              round(max(rim["angle"] for rim in rims), 5), "max seam (mm)",
              max(rim["seam"] for rim in rims))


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
    print("Verified Tailor 38")
