"""Audit mounted revisions after the viewer applies its clearance solve."""

import json
import numpy as np
from motion445_skin import read, skin_mesh, analyze
from motion475_stage import STAGE, MODEL, OUT, NAMES
from motion442_wrist import evaluate


def main():
    _, doc, arr = read(STAGE / MODEL)
    parts = skin_mesh(doc, arr)
    report = {}
    for k in NAMES:
        data = json.loads((OUT / "views" / (k + ".json")).read_bytes())["frames"]
        base = json.loads(
            (OUT.parent / "motion445/views" / (k + ".json")).read_bytes()
        )["frames"]
        deviations = {}
        for bone in data[0]["joints"]:
            if not bone.endswith(("Shoulder", "UpperArm", "LowerArm", "Hand", "Hips")):
                continue
            delta = (
                np.linalg.norm(
                    [
                        np.array(a["joints"][bone][:3]) - b["joints"][bone][:3]
                        for a, b in zip(data, base, strict=True)
                    ],
                    axis=1,
                )
                * 1000
            )
            j = int(delta.argmax())
            deviations[bone] = [j, round(float(delta[j]), 4)]
        peak = max(deviations, key=lambda k: deviations[k][1])
        print(k, peak, deviations[peak])
        x = analyze(doc, arr, parts, OUT / "views" / (k + ".json"))
        report[k] = dict(maxima=deviations, skin=x)
    (OUT / "skin.json").write_text(json.dumps(report, indent=2))
    evaluate("475")


if __name__ == "__main__":
    main()
