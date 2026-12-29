"""Separate review receipts from the stable game / proposal catalog."""

import json
import csv
from pathlib import Path
from hashlib import sha256
from datetime import datetime

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming"
TARGET = ROOT / "motion438/weapon-review.js"


def publish():
    rows = []
    for tag in (744, 745, 754, 755, 756, 762, 764, 772, 785):
        p = ROOT / f"motion{tag}"
        if not (p / "trial.json").exists() or not (p / "serve.log").exists():
            continue
        audit = (
            json.loads((p / "audit.json").read_bytes())
            if (p / "audit.json").exists()
            else {}
        )
        for t in json.loads((p / "trial.json").read_bytes()):
            k = t["clip"]
            path = p / f"views/{k}.json"
            ok = (
                path.exists()
                and (p / f"views/{k}.jpg").exists()
                and audit.get(k, {}).get("receipt")
                == sha256(path.read_bytes()).hexdigest()
            )
            cols = json.loads(path.read_bytes())["cols"] if ok else []
            rows.append([tag, k, t["design"], ok, cols])
    rows = list({r[1]: r for r in rows}.values())
    pack = next(
        (
            n
            for n in (786, 773, 765, 760, 758)
            if (ROOT / f"motion{n}/Amemori-428-motions.glb").exists()
            and (ROOT / f"motion{n}/manifest.json").exists()
            and json.loads((ROOT / f"motion{n}/manifest.json").read_bytes())["stage"]
            == max(r[0] for r in rows)
        ),
        None,
    )
    evidence = {}
    if pack == 786:
        with (ROOT / "motion786/coverage.csv").open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                evidence[row["clip"]] = [
                    row["tier"],
                    row["same_side_samples"],
                    row["source"],
                ]
        if len(evidence) != 124 or not all(row[1] in evidence for row in rows):
            raise ValueError("Incomplete source inventory")
    payload = {
        "sources": evidence,
        "pack": pack,
        "items": rows,
        "when": datetime.now().strftime("%m/%d %H:%M"),
    }
    file = TARGET.with_suffix(".pending")
    file.write_text("window.heldReview(" + json.dumps(payload) + ")", encoding="utf8")
    file.replace(TARGET)


if __name__ == "__main__":
    publish()
