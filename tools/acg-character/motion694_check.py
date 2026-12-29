"""Reuse the calibrated 428 tube checker against only the independent 694 files."""

import json
import sys
import numpy as np
from motion694_body import OUT, CLIPS
import motion621_check as audit
import motion621_view as views


def inspect():
    audit.OUT = views.OUT = OUT
    if "check" in sys.argv:
        rows = {s: audit.inspect(s) for s in reversed(CLIPS)}
        (OUT.parent / "validation.json").write_text(json.dumps(rows, indent=2) + "\n")
    if "view" in sys.argv:
        for clip in CLIPS:
            views.view(clip)
    if "pose" in sys.argv:
        from motion671_verify import classify, test, projector, skin_mesh
        from motion430_fist import surface, deform
        from motion502_digits import test_points
        from motion434_screen import fk
        import motion429_hands as h

        doc = audit.setup()[0]
        from motion694_body import SOURCE, read

        _, _, arr = read(SOURCE)
        names, x, n, c, faces, idx, w = skin_mesh(doc, arr)
        tag = np.array(names)[idx[np.arange(len(w)), w.argmax(1)]]
        label = np.array([classify(b) for b in tag])
        place = projector(x, idx, w, len(names))
        groups = {
            k: faces[(label[faces] == k).any(1)]
            for k in ["Left", "Right", "LeftLeg", "RightLeg", "Trunk", "Head"]
        }
        pairs = [("Left", "Right")]
        for s in h.SIDES:
            groups[s + "Upper"] = faces[
                ((tag[faces] == s + "UpperArm") & (abs(x[faces, 0]) > 0.220)).all(1)
            ]
            pairs.extend(
                [
                    (a, k)
                    for a in [s, s + "Upper"]
                    for k in ["LeftLeg", "RightLeg", "Trunk", "Head"]
                ]
            )
        info = {}
        for name, n in reversed(CLIPS.items()):
            data = dict(np.load(OUT / f"{name}_{4 * (n - 1) + 1}.npz"))
            keys = json.loads((h.BASE / "motion429/rig.json").read_bytes())["core"]
            q = {k: data[k] for k in list(keys) + ["hip", "time"]}
            m, d = fk(doc, arr, q)
            info[name] = {"hits": {}, "digits": {}, "floor_mm": []}
            for i in range(len(q["time"])):
                mats = np.stack([d[k][i, :3] for k in names])
                v = place(mats)
                info[name]["floor_mm"].append(round(float(v[:, 1].min() * 1000), 4))
                if n == 60 and i % 4:
                    continue
                hits = {
                    a + "-" + b: count
                    for a, b in pairs
                    if (count := test(v[groups[a]], v[groups[b]]))
                }
                if hits:
                    info[name]["hits"][i / 4] = hits
            for s in h.SIDES:
                f, labels, g, x0 = surface(doc, arr, s)
                ids = [
                    np.flatnonzero([k.startswith(b) for k in labels])
                    for b in (*h.DIGITS, "Hand")
                ]
                for i in range(len(q["time"])):
                    posed = deform(g, {k: d[k][i] for k in g}, len(x0))
                    counts = test_points(posed, f, ids, labels)
                    if counts:
                        info[name]["digits"][s + str(i / 4)] = dict(counts)
            print(
                name,
                len(info[name]["hits"]),
                len(info[name]["digits"]),
                min(info[name]["floor_mm"]),
                flush=True,
            )
        (OUT.parent / "crossings.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    inspect()
