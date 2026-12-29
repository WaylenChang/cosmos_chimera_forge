"""Check sampled lower-sleeve curvature, relative travel and reversal timing."""

import json
import sys
from pathlib import Path
import numpy as np

room = Path(sys.argv[1])
baseline = sys.argv[2] if len(sys.argv) > 2 else "114"
control = room.parent / (
    "rain82silk115/base" if baseline == "114" else f"rain82silk{int(baseline)}/check"
)
runs = [
    json.loads((p / "result.json").read_bytes())["results"]
    for p in (control, room / "check")
]
report = {}
for clip in dict.fromkeys(f["name"] for f in runs[0]):
    data = []
    for run in runs:
        frames = [f for f in run if f["name"] == clip][:-2]
        pts = np.array([[p["points"] for p in f["values"]] for f in frames]).reshape(
            -1, 4, 9, 15, 3
        )
        data.append(pts[:, :, 2:, 4:])
    a, b = data

    def bend(x):
        e = np.diff(x, axis=2)
        e /= np.maximum(np.linalg.norm(e, axis=-1, keepdims=True), 1e-9)
        return np.degrees(
            np.arccos(np.clip((e[:, :, 1:] * e[:, :, :-1]).sum(-1), -1, 1))
        )

    def relative(x):
        return np.diff(x[:, :, -1, -2] - x[:, :, 0, -2], axis=0)

    def peaks(x):
        return np.linalg.norm(relative(x), axis=-1).argmax(axis=0)

    row = dict(
        bend_deg=[float(bend(x).mean()) for x in data],
        peak_shift_steps=(peaks(b) - peaks(a)).tolist(),
        relative_delta_mm=float(
            np.linalg.norm(relative(b) - relative(a), axis=-1).max() * 1000
        ),
        max_shift_mm=float(np.linalg.norm(a - b, axis=-1).max() * 1000),
    )
    print(
        clip,
        *np.round(row["bend_deg"], 3),
        row["peak_shift_steps"],
        round(row["max_shift_mm"], 2),
    )
    report[clip] = row
(room / "curvature.json").write_text(json.dumps(report, indent=2, allow_nan=False))
