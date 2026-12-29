"""Read-only recovery for the 90 -> 91 -> 92 Amemori sleeve studies."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
import math
from pathlib import Path
import subprocess
import sys

from resume_amemori import CLIPS, ROOT, ROOMS, check_room, evidence, read, require
from resume_fold90 import check_dense, check_grid
from verify_silk91 import compare, contacts

HERE = Path(__file__).resolve().parent
STUDIES = {91: ("silk91", "third", "tension91"), 92: ("silk92", "check", "drape92")}
FORGE = "chr_craft_forge"
COUNTS = {**CLIPS, FORGE: 50}
PANELS = [
    ("Draped_silk" + suffix, side)
    for suffix, side in zip(
        ("", "001", "002", "003"), ("Right", "Right", "Left", "Left"), strict=True
    )
]


def validate(dense, hits):
    rows = dense["results"]
    order = [(clip, j) for clip, count in COUNTS.items() for j in range(count)]
    require([(r["name"], r["j"]) for r in rows] == order, "Unexpected dense grid")
    n = sum(CLIPS.values())
    check_dense(rows[:n])
    check_grid(hits[:8])
    require(
        [r["name"] for r in hits] == [c for c in COUNTS for _ in range(4)],
        "Unexpected contact grid",
    )
    for clip, count in COUNTS.items():
        seq = [r for r in rows if r["name"] == clip]
        duration = seq[1]["t"] * (count - 2)
        require(0.032 < seq[1]["t"] < 0.034, "Wrong sampling interval")
        for j, row in enumerate(seq):
            require(
                math.isclose(
                    row["t"], duration * (j % (count - 2)) / (count - 2), abs_tol=1e-9
                ),
                "Clock or wrap drift",
            )
            require(
                [(p["n"], p["side"]) for p in row["values"]] == PANELS,
                "Missing or swapped panel",
            )
            for key, size in (("bones", 4416), ("loads", 24)):
                require(
                    len(row[key]) == size and all(map(math.isfinite, row[key])), key
                )
            for p in row["values"]:
                require(
                    len(p["points"]) == 405 and all(map(math.isfinite, p["points"])),
                    "Invalid world sample",
                )
                require(
                    len(p["bands"]) == 4
                    and math.isclose(sum(p["bands"][:2]), p["area"])
                    and p["seam"] == 0,
                    "Area or seam drift",
                )
                require(
                    len(p["paths"]) == 4
                    and len(p["strain"]) == 3
                    and p["strain"] == sorted(p["strain"])
                    and p["strain"][-1] <= p["maxEdge"],
                    "Invalid strain",
                )
                require(
                    all(
                        math.isfinite(x) and x > 0
                        for x in p["bands"] + p["paths"] + p["strain"] + [p["maxEdge"]]
                    ),
                    "Invalid material measurement",
                )
                require(
                    [c["k"] for c in p["columns"]] == [14, 22, 30, 38, 46, 52, 56],
                    "Station drift",
                )
                end = p["columns"][-1]
                require(
                    end["drop"] > 0
                    and math.isclose(end["drop"], end["root"][1] - end["end"][1]),
                    "Cuff inversion",
                )
        for j, row in enumerate(r for r in hits if r["name"] == clip):
            require(
                math.isclose(row["t"], duration * j / 4, abs_tol=1e-8),
                "Wrong contact phase",
            )
            pairs = row["hits"]
            require(
                all(type(v) is int and v >= 0 for v in pairs.values()), "Bad hit count"
            )
            require(
                all(
                    "Draped silk" + suffix in pairs
                    for suffix in ("", ".001", ".002", ".003")
                ),
                "Missing self screen",
            )
            for pair in (
                "Draped silk|Draped silk.001",
                "Draped silk.002|Draped silk.003",
            ):
                require(
                    pairs["separate:" + pair] <= pairs[pair], "Invalid opposing subset"
                )
        for j in (0, (count - 2) // 2):
            pictures = dense["pictures"][clip + str(j)]
            require(
                len(pictures) == 3
                and all(p.startswith("data:image/jpeg;base64,") for p in pictures),
                "Missing views",
            )


def verify(version):
    builder, name, test = STUDIES[version]
    room, control = [ROOT / ROOMS[v][0] for v in (version, version - 1)]
    subprocess.run(
        [sys.executable, "-B", HERE / (builder + ".py"), "--check"], check=True
    )
    subprocess.run(["node", HERE / ("test_" + test + ".cjs")], check=True)
    for folder, owner in (("base", version - 1), (name, version)):
        dense = evidence(version, folder, owner)
        hits = evidence(version, folder + "hit", owner)["results"]
        validate(dense, hits)
        if version == 92 and owner == 91:
            for suffix in ("", "hit"):
                require(
                    (room / (folder + suffix) / "result.json").read_bytes()
                    == (control / ("third" + suffix) / "result.json").read_bytes(),
                    "Mixed 91 control",
                )
    with redirect_stdout(StringIO()):
        metrics = compare(
            name, free_hem=version == 92, write=False, room=room, control=control
        )
        counts = contacts(name, write=False, room=room, control=control)
    require(counts == read(room / name / "contacts.json"), "Contact report drift")
    stored = read(room / name / "comparison.json")
    for clip, item in metrics.items():
        require(item["rows"] == stored[clip]["rows"], "Material report drift")
        for key in ("speed", "velocityChange"):
            require(math.isclose(item[key], stored[clip][key]), "Velocity drift")
        rows = item["rows"]
        summary = []
        for key, idx in (("bands", 1), ("strain", 2), ("maxEdge", None)):

            def values(version_key):
                return [
                    r[version_key][key] if idx is None else r[version_key][key][idx]
                    for r in rows
                ]

            old, new = values("old"), values("new")
            worse = sum(b > a + 1e-6 for a, b in zip(old, new, strict=True))
            summary.append(f"{key} {max(old):.3f}->{max(new):.3f} ({worse} worse)")
        print(version, clip, ", ".join(summary))
        print("  pairs [old, new, worse, added]", counts["counts"][clip])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", type=int, nargs="+", choices=(90, 91, 92), default=[])
    args = parser.parse_args()
    require(__debug__, "Run without -O to preserve verification assertions")
    for version in (90, 91, 92):
        check_room(version, version in args.live)
    for version in STUDIES:
        verify(version)
    print(
        "Verified both pairs, 145 frames and 12 contact poses each. No visual acceptance."
    )


if __name__ == "__main__":
    main()
