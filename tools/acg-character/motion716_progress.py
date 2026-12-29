"""Publish bounded 716 review receipts to the local dashboard marker."""

import json
from datetime import datetime
from pathlib import Path
import sys
import time

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
ROOT = ART / "motion438"
OUT = ART / "motion716"


def update():
    if (ART / "motion724/switches.json").exists():
        return True
    clips = json.loads((OUT / "trial.json").read_bytes())
    checks = json.loads((OUT / "audit.json").read_bytes())
    done = [r["clip"] for r in clips if checks.get(r["clip"], {}).get("trial") == r]
    switches = ART / "motion719/switches.json"
    switched = switches.exists() and not json.loads(switches.read_bytes())["problems"]
    marker = ROOT / "progress-version.js"
    state = dict(
        count=len(done),
        total=len(clips),
        switched=switched,
        stamp=datetime.fromtimestamp(
            (switches if switched else OUT / "audit.json").stat().st_mtime
        )
        .astimezone()
        .isoformat(),
    )
    page = marker.read_text().split("\nwindow.AGCtrial=")[0]
    payload = page + "\nwindow.AGCtrial=" + json.dumps(state) + ";"
    if payload != marker.read_text():
        temp = ROOT / "progress-716.part"
        temp.write_text(payload)
        if marker.read_text().startswith(page):
            temp.replace(marker)
        print(state, flush=True)
    return switched


if __name__ == "__main__":
    for _ in range(90 if "--follow" in sys.argv else 1):
        try:
            if update():
                break
        except json.JSONDecodeError:
            if "--follow" not in sys.argv:
                raise
        if "--follow" in sys.argv:
            time.sleep(6)
