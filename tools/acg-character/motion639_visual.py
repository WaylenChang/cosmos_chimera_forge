"""Join per-clip reviews with the current hand sheets, retaining the pre-correction notes."""

import csv
import motion668_review as review
from pathlib import Path
from hashlib import sha256
import json

from motion429_rig import require

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
OUT = BASE / "motion639"


def rows(path):
    with (BASE / path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    latest = {
        r["clip"]: r
        for r in rows("motion438/register.csv")
        if r["design"] in ("bare only", "bare field cast")
    }
    reviews = rows("motion636/visual.csv") + rows("motion637/visual.csv")
    prior = {r["clip"]: r for r in rows("motion635/register.csv")}
    require(
        len(latest) == len(reviews) == 94
        and set(latest) == set(prior) == {r["clip"] for r in reviews},
        "scope",
    )
    out = []
    for r in reviews:
        k = r["clip"]
        x = latest[k]
        y = prior[k]
        path = BASE / "motion438" / x["image"]
        tag = x["study"]
        require(
            path.resolve()
            == (BASE / ("motion" + tag) / "views" / (k + ".jpg")).resolve(),
            "sheet",
        )
        sheet = sha256(path.read_bytes()).hexdigest()
        receipt = sha256(path.with_suffix(".json").read_bytes()).hexdigest()
        if k in review.STUDY:
            require(review.STUDY[k] == int(tag), k)
            proof = json.loads((BASE / ("motion" + tag) / (k + ".json")).read_bytes())
            require(
                proof["receipt"] == receipt and not any(proof["hits"].values()),
                k + " digit review",
            )
            review.visual(r)
        elif k == "chr_field_deploy":
            require(tag == "638" and y["study"] == "559", "cast")
            test = json.loads((BASE / "motion638" / (k + ".json")).read_bytes())
            require(
                test["receipt"] == receipt and not any(test["hits"].values()),
                "cast digits",
            )
            r["rotation"] = (
                "Forearms now carry the axial turn. Hand orientation and digit positions agree with 559 through 48 mounted steps."
            )
            r["visual"] = (
                "Study 638. The right hand stays low through placement. The wrist follows the arm at f35-38, then rises as the torso recovers. Left fingers trail beside the knee."
            )
            r["issue"] = (
                "Soles checked. No prop. Left fingertips partially obscured near the knee. Floor interaction needs the game target."
            )
        elif k == "chr_ledge_climb_up":
            require(tag == "641" and y["study"] == "445", "climb")
            test = json.loads((BASE / "motion641" / (k + ".json")).read_bytes())
            report = json.loads((BASE / "motion641/skin.json").read_bytes())["report"]
            require(
                test["receipt"] == receipt and not any(test["hits"].values()),
                "climb digits",
            )
            require(
                report["frames"] == 104
                and len(report["crossings"]) == 9
                and not any(report["crossings"].values()),
                "climb contact",
            )
            r.update(
                gesture="Both palms spread into support with thumbs on the inside.",
                rotation="Knuckles face up through the knee lift. The hands leave support and turn in at the sides.",
                visual="Study 641. The right wrist clears the rising knee through f45-53. No crossing in nine mounted body pairs.",
                issue="Hands pass over hair and costume in projection. No platform mesh. The controller must supply ascent and environment hand anchors.",
            )
        else:
            require(
                tag == y["study"]
                and sheet == y["sheet_sha256"]
                and receipt == y["receipt_sha256"],
                k,
            )
        out.append(
            dict(
                clip=k,
                study=tag,
                steps=x["digit_steps"],
                **{a: v for a, v in r.items() if a != "clip"},
                image=x["image"],
                sheet_sha256=sheet,
                receipt_sha256=receipt,
            )
        )
    require(sum(int(r["steps"]) for r in out) == 4197, "steps")
    OUT.mkdir(exist_ok=True)
    with (OUT / "visual.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out[0])
        w.writeheader()
        w.writerows(out)
    print(len(out), "reviews")


if __name__ == "__main__":
    main()
