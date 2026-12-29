"""Compare floor triangle identities and material path changes per wall."""

import json
import csv
import numpy as np
from motion488_stage import OUT
from motion488_measure import NAMES
from motion429_rig import require


def main():
    rows = []
    summary = {}
    for k in NAMES:
        baseline, trial = [
            json.loads((OUT / f"motion{stage}/views" / (k + ".json")).read_bytes())
            for stage in (484, 488)
        ]
        require(trial["cols"] == baseline["cols"] and trial["n"] == baseline["n"], k)
        for i, (a, b) in enumerate(
            zip(baseline["frames"], trial["frames"], strict=True)
        ):
            require(
                len(a["silk"]) == 4 and a["silk"].keys() == b["silk"].keys(), "sleeves"
            )
            require(a["joints"] == b["joints"], k + " pose drift")
            for name, y in b["silk"].items():
                for wall, (u, v) in enumerate(zip(a["silk"][name], y, strict=True)):

                    def ratio(field):
                        delta = np.array(v[field]) / np.array(u[field]) - 1
                        return round(100 * float(delta[np.argmax(abs(delta))]), 4)

                    p = set(u["hit"])
                    q = set(v["hit"])
                    rows.append(
                        dict(
                            clip=k,
                            frame=i,
                            piece=name,
                            wall=wall,
                            min_before_mm=round(1000 * a["floor480"][name][1], 3),
                            min_after_mm=round(1000 * b["floor480"][name][1], 3),
                            old=len(p),
                            new=len(q),
                            added=len(q - p),
                            removed=len(p - q),
                            tiny_before=u["small"],
                            tiny_after=v["small"],
                            area_pct=round(100 * (v["area"] / u["area"] - 1), 4),
                            warp_pct=ratio("warp"),
                            weft_pct=ratio("weft"),
                        )
                    )
        sample = [r for r in rows if r["clip"] == k]
        worst = {}
        for field in ["area_pct", "warp_pct", "weft_pct"]:
            r = max(sample, key=lambda x: abs(x[field]))
            worst[field] = [r[field], r["piece"], r["wall"], r["frame"]]
        summary[k] = dict(
            steps=trial["n"],
            before=min(r["min_before_mm"] for r in sample),
            after=min(r["min_after_mm"] for r in sample),
            new_faces=sum(r["added"] for r in sample),
            removed_faces=sum(r["removed"] for r in sample),
            remaining=sum(r["new"] for r in sample),
            more_tiny=sum(r["tiny_after"] > r["tiny_before"] for r in sample),
            worst=worst,
        )
        print(k, summary[k])
    with (OUT / "walls.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
