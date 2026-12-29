"""Compare mounted poses against local GLB values and pack review thumbnails."""

from pathlib import Path
import csv
import json
import sys
from PIL import Image, ImageDraw
import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
from motion429_rig import require
from human_deformation import read

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
MODEL = "amemori_sumiha.glb"


def run(revision):
    require(revision in ["430", "432", "445"], "unknown study")
    root = BASE / ("motion" + revision)
    stage = BASE / "astraArt18/fitting" / root.name
    meta = json.loads((stage / (revision + ".json")).read_bytes())["inputs"]
    _, d, a = read(stage / MODEL)
    clips = {c["name"]: c for c in d["animations"]}
    names = [row["clip"] for row in json.loads((root / "trial.json").read_bytes())]
    dest = root / "dressed"
    dest.mkdir(exist_ok=True)
    records = []
    done = []
    for name in names:
        path = root / "views" / (name + ".json")
        if not path.is_file():
            continue
        data = json.loads(path.read_bytes())
        require(
            data["entry"] == name == data["clip"] and data["available"] == names, name
        )
        folder = stage / data["folder"]
        served = json.loads((folder / "served.json").read_bytes())
        require(
            served
            == {
                "studio.js": meta["studio.js"],
                "amemori_sumiha-astra_fit.glb": meta[MODEL],
            },
            "pin",
        )
        if revision == "445":
            require(data["bare"], "missing bare-mode receipt")
        frames = data["frames"]
        t = np.array([f["time"] for f in frames])
        require(
            len(t) == data["n"] and abs(t - np.arange(len(t)) / 30).max() < 1e-5,
            "clock",
        )
        clip = clips[name]
        row = {"clip": name, "frames": len(t)}
        for side in ("Left", "Right"):
            err = {
                k: 0
                for k in (
                    "UpperArm",
                    "LowerArm",
                    "Hand",
                    "Thumb",
                    "Index",
                    "Middle",
                    "Ring",
                    "Little",
                )
            }
            for ch in clip["channels"]:
                key = d["nodes"][ch["target"]["node"]]["name"]
                if not key.startswith(side) or ch["target"]["path"] != "rotation":
                    continue
                part = next(
                    (
                        k
                        for k in err
                        if key == side + k
                        or key
                        in [
                            side + k + j for j in ("Proximal", "Intermediate", "Distal")
                        ]
                    ),
                    None,
                )
                if part is None:
                    continue
                sample = clip["samplers"][ch["sampler"]]
                grid = a(sample["input"]).ravel().astype(float)
                expect = Slerp(grid, R.from_quat(a(sample["output"])))(
                    t.clip(grid[0], grid[-1])
                )
                actual = R.from_quat([f["joints"][key][3:] for f in frames])
                err[part] = max(
                    err[part],
                    round(
                        float(np.degrees((actual * expect.inv()).magnitude()).max()), 4
                    ),
                )
            row.update({side + k: v for k, v in err.items()})
        done.append(name)
        records.append(row)
    with (dest / "overlays.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
    for i in range(0, len(done), 8):
        pack = Image.new("RGB", (1280, 8 * 159), "#15212e")
        pen = ImageDraw.Draw(pack)
        for j, k in enumerate(done[i : i + 8]):
            with Image.open(root / "views" / (k + ".jpg")) as im:
                cols = im.width // 318
                require(cols == 5, "preview layout")
                y = j * 159
                pen.text((4, y + 1), k, "white")
                for r in range(2):
                    strip = im.crop((0, r * 328 + 21, 1590, r * 328 + 318))
                    pack.paste(
                        strip.resize((640, 137), Image.Resampling.LANCZOS),
                        (r * 640, y + 18),
                    )
        pack.save(dest / (str(i) + ".jpg"), quality=92)
    print(revision, len(done), sum(r["frames"] for r in records))
    for key in ["Hand", "LowerArm", "UpperArm", "Thumb", "Index"]:
        print(
            key,
            sorted(
                [(max(x["Left" + key], x["Right" + key]), x["clip"]) for x in records],
                reverse=True,
            )[:3],
        )


if __name__ == "__main__":
    for rev in sys.argv[1:]:
        run(rev)
