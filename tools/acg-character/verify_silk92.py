"""Pair 92 against the archived 91 mounted captures, keeping originals intact."""

from pathlib import Path
import json
import shutil
import subprocess
import sys
import numpy as np
import verify_silk91 as audit

control = audit.ROOT / "rain82silk91"
room = audit.ROOT / "rain82silk92"
for suffix in ("", "hit"):
    dest = room / ("base" + suffix)
    dest.mkdir(exist_ok=True)
    for f in ("mount.json", "served.json", "result.json"):
        src = control / ("third" + suffix) / f
        if not (dest / f).exists():
            shutil.copyfile(src, dest / f)
        if src.read_bytes() != (dest / f).read_bytes():
            raise ValueError(f)
audit.contacts("check", room=room, control=control)
if "--contacts" not in sys.argv:
    audit.compare("check", free_hem=True, room=room, control=control)
    subprocess.run(
        [
            sys.executable,
            "-B",
            Path(__file__).with_name("review_silk91.py"),
            "--study",
            "92",
        ],
        check=True,
    )
    results = json.loads((room / "check/comparison.json").read_bytes())
    for name, clip in results.items():
        for field in ("bands", "strain", "maxEdge"):
            increases = [
                (r["mesh"], r["j"])
                for r in clip["rows"]
                if np.atleast_1d(r["new"][field])[-1]
                > np.atleast_1d(r["old"][field])[-1] + 1e-6
            ]
            print(name, field, len(increases), increases[:5])
