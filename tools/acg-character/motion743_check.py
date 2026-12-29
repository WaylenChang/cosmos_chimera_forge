"""Reconstruct closed hands, direction and garment-free surface contacts on the fitted 428 rig."""

import json
import numpy as np
from motion743_body import OUT, rig, weapon
from motion732_skin import skin_mesh, regions, deform_blocks, hits, fk
from motion462_verify import overlap
from hashlib import sha256
import sys


def run(mode):
    _, doc, arr = rig.read(rig.SOURCE)
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    blocks, checks = regions(names, faces, j, w, x)
    index = faces.reshape(-1, 3)
    tool = weapon(mode)
    geo = tool.geometry()["gun"]
    p = geo[0]
    count, shot, _ = rig.TYPES[mode]
    for letter in ("r", "l"):
        k = f"chr_atk_ranged_{mode}_{letter}"
        file = OUT / f"body/{k}_{4 * count - 3}.npz"
        data = dict(np.load(file))
        m, d = fk(doc, arr, data)
        report = dict(
            keys=len(data["time"]),
            sha256=sha256(file.read_bytes()).hexdigest(),
            skin={},
            weapon={},
            fingers={},
            mount={},
            distance=9999.0,
        )
        for s, prefix in (("Right", ""), ("Left", "left_")):
            M = m[s + "Hand"] @ data[prefix + "mount"]
            report["mount"][s] = float(
                max(
                    abs(M[:, :3, 3] - data[prefix + "origin"]).max(),
                    abs(M[:, :3, :3] - data[prefix + "rotation"]).max(),
                )
            )
        matrices = np.stack([d[name][:, :3, :] for name in names], 1)
        keys = sorted(
            range(len(matrices)), key=lambda i: abs(i - 4 * shot) if i else 0.1
        )
        checked = set()
        for i in keys:
            v = deform_blocks(matrices[i], j, w, x)
            issues = hits(v, blocks, checks)
            if issues:
                report["skin"][i] = issues
            left = []
            for s, prefix in (("Right", ""), ("Left", "left_")):
                rot, origin = data[prefix + "rotation"][i], data[prefix + "origin"][i]
                z = (v - origin) @ rot
                left.append(p @ rot.T + origin)
                # Each grip has one rigid finger pose per index phase. Check all distinct phases.
                active = s[0].lower() == letter
                sign = (s, min(16, abs(i - 4 * shot)) if active else 16)
                radius = np.linalg.norm(z, axis=1)
                candidates = index[(radius[index] < 0.36).any(1)]
                if sign in checked:
                    static = np.array(
                        [
                            b.startswith(s)
                            and ("Hand" in b or any(t in b for t in rig.h.DIGITS))
                            for b in names
                        ]
                    )
                    mask = static[j].all(1)
                    candidates = candidates[~mask[candidates].all(1)]
                checked.add(sign)
                near = (z > p.min(0) - 0.02).all(1) & (z < p.max(0) + 0.02).all(1)
                candidates = candidates[near[candidates].any(1)]
                if len(candidates):
                    hit = overlap(z, candidates, labels, geo)
                    if hit:
                        report["weapon"][f"{s}-{i}"] = hit
                if active and i == 4 * shot:
                    tip = z[
                        np.isin(labels, [s + "IndexIntermediate", s + "IndexDistal"])
                    ]
                    test = tip[
                        (abs(tip[:, 0]) <= 0.003)
                        & (tip[:, 1] > 0.022)
                        & (tip[:, 1] < 0.033)
                    ]
                    report["trigger_mm"] = (
                        float(test[:, 2].min() * 1000 - 39.9) if len(test) else None
                    )
            gap = np.maximum.reduce(
                [
                    left[0].min(0) - left[1].max(0),
                    left[1].min(0) - left[0].max(0),
                    np.zeros(3),
                ]
            )
            report["distance"] = min(
                report["distance"], float(np.linalg.norm(gap) * 1000)
            )
            if len(report["weapon"]) > 4:
                break
        report["hand_pose_cases"] = len(checked)
        report["processed"] = keys.index(i) + 1
        (OUT / (k + ".json")).write_text(json.dumps(report, indent=2, default=int))
        print(
            k,
            report["processed"],
            len(report["skin"]),
            list(report["weapon"].items())[:2],
            report.get("trigger_mm"),
            report["distance"],
            flush=True,
        )


if __name__ == "__main__":
    for mode in sys.argv[1:] or ("line", "cone", "arc"):
        run(mode)
