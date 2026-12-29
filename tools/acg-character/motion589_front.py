"""Front orthographic and perspective separations, horizontal or vertical."""

from motion589_check import load, OUT
import numpy as np
import json


def verify():
    data, w, skin, f, labels, q = load()
    head = np.unique(f[labels == "Head"])
    boxes = []
    for i in range(141):
        v = skin(4 * i)[head]
        p = data["banner_position"][i] @ data["rotation"][i].T + data["origin"][i]
        row = {"key": i / 4}
        for distance in [None, 2, 3, 5]:

            def project(t):
                cp = t[:, :2] - np.array([0, 0.9])
                return (
                    cp if distance is None else cp * distance / (distance - t[:, 2:3])
                )

            face = project(v)
            for name, xyz in [("cloth", p[456:]), ("bar", p[96:456])]:
                panel = project(xyz)
                sep = np.maximum(panel.min(0) - face.max(0), face.min(0) - panel.max(0))
                row[f"{name}_{distance}"] = round(1000 * float(sep.max()), 2)
        boxes.append(row)
    print({k: min((r[k], r["key"]) for r in boxes) for k in boxes[0] if k != "key"})
    (OUT.parent / "front.json").write_text(json.dumps(boxes, indent=2), encoding="utf8")


if __name__ == "__main__":
    verify()
