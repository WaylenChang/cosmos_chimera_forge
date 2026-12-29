"""Check manual observations against the 429 catalogue and index independent views.

This offline tool reads the annotated evidence only. It never requests a video,
serializes model poses or fills missing joints.
"""

from collections import Counter
import csv
import json
import re
from pathlib import Path

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = ART / "motion459"
EXPECTED = {
    "chr_cook_chop_prep": {"upper", "onion", "knife"},
    "chr_craft_mix_alchemy": {"cauldron", "bowl"},
    "chr_craft_water": {"bottle"},
    "chr_farm_plant": {"patch", "kneel", "pinch", "cover"},
    "chr_cook_camp": {"pot"},
    "chr_gather_forage": {"pod"},
}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def main():
    with (ART / "motion429/all-actions.csv").open(encoding="utf-8-sig") as f:
        catalog = {r["clip"]: r for r in csv.DictReader(f)}
    raw = json.loads((OUT / "observations.json").read_bytes())
    rows = []
    summary = {}
    flat = []
    for shot in raw["records"]:
        clip, scene = shot["clip"], shot["shot"]
        check(
            clip in catalog and scene in EXPECTED[clip] and scene not in summary, scene
        )
        check(
            re.fullmatch(
                r"https://www\.youtube\.com/watch\?v=[a-zA-Z0-9_-]{11}", shot["url"]
            ),
            scene,
        )
        frames = [r["frame"] for r in shot["observations"]]
        check(frames == sorted(set(frames)) and len(frames) >= 3, scene)
        if shot["space"] == "320x180":
            w, h = 320, 180
        else:
            m = re.fullmatch(
                r"1280x720\+(\d+)\+(\d+):(\d+)x(\d+)>240x240", shot["space"]
            )
            check(m, scene)
            x, y, u, v = map(int, m.groups())
            check(x + u <= 1280 and y + v <= 720 and min(u, v) > 0, scene)
            w = h = 240
        grades = Counter()
        for obs in shot["observations"]:
            frame = obs["frame"]
            for label, (x, y, grade) in obs["points"].items():
                check(0 <= x < w and 0 <= y < h and grade in ("H", "M", "L"), scene)
                grades[grade] += 1
                flat.append(
                    dict(
                        clip=clip,
                        shot=scene,
                        frame=frame,
                        seconds=round(frame / 30, 3),
                        phase=obs["phase"],
                        landmark=label,
                        x=x,
                        y=y,
                        grade=grade,
                        space=shot["space"],
                    )
                )
        row = dict(
            clip=clip,
            shot=scene,
            batch=catalog[clip]["batch"],
            source=shot["url"],
            uploader=shot["uploader"],
            kind=shot["kind"],
            first=frames[0],
            last=frames[-1],
            start_s=round(frames[0] / 30, 3),
            end_s=round(frames[-1] / 30, 3),
            sample_count=len(frames),
            high=grades["H"],
            medium=grades["M"],
            low=grades["L"],
            action=shot["action"],
            limits=shot["limits"],
        )
        summary[scene] = row
        rows.append(row)
    check(set(summary) == set().union(*EXPECTED.values()), "Missing view")
    for clip, views in EXPECTED.items():
        check({r["shot"] for r in rows if r["clip"] == clip} == views, clip)
    for name, table in [("matrix", rows), ("points", flat)]:
        with (OUT / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
            out = csv.DictWriter(f, fieldnames=list(table[0]))
            out.writeheader()
            out.writerows(table)
    print(
        "IDs",
        len(EXPECTED),
        "views",
        len(rows),
        "samples",
        sum(r["sample_count"] for r in rows),
        "points",
        len(flat),
        "uploads",
        len(set(r["source"] for r in rows)),
    )


if __name__ == "__main__":
    main()
