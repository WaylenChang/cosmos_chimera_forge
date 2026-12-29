"""Join the final direction correction, a clean idle control and the full replay."""

import json
import sys
from stage418 import check, ROOM, release
import audit418
import index418


def finish(full, folder):
    index418.build(full, folder)
    before = index418.load(full, "trace")["clips"]
    after = index418.load(folder, "trace")["clips"]
    for key, row in after.items():
        assert row["gear"] == before[key]["gear"]
        for a, b in zip(row["rows"], before[key]["rows"], strict=True):
            assert all(
                x == y
                for i, (x, y) in enumerate(zip(a, b, strict=True))
                if i not in (4, 5, 11, 12)
            )
    samples = []
    for key, row in (before | after).items():
        for j, tick in enumerate(row.get("skin", [])):
            for obj, side, groups in tick:
                for digit, (gap, inside, count) in groups.items():
                    samples.append((key, j, obj, side, digit, gap, inside, count))
    digit = [a for a in samples if a[4] != "Hand"]
    summary = {
        "full": full.name,
        "correction": folder.name,
        "verified": list(after),
        "actions": len(before),
        "ticks": sum(c["n"] for c in before.values()),
        "replayed": sum(c["n"] for c in after.values()),
        "finger_samples": len(digit),
        "inside_points": sum(a[6] for a in samples),
        "finger_min": min(digit, key=lambda a: a[5]),
        "finger_max": max(digit, key=lambda a: a[5]),
        "palm_min": min((a for a in samples if a[4] == "Hand"), key=lambda a: a[5]),
        "players": [index418.load(d, "served")["studio.js"] for d in [full, folder]],
        "model": release.digest(ROOM / "amemori_sumiha.glb"),
    }
    (ROOM / "summary418.json").write_text(json.dumps(summary, indent=2))
    print(summary, flush=True)


if __name__ == "__main__":
    check()
    full = ROOM / sys.argv[1]
    folder = ROOM / sys.argv[2] if len(sys.argv) > 2 else audit418.scan(index418.FIXES)
    finish(full, folder)
