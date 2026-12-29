"""Standalone single-clip audits with a temporary 30 Hz subset for 742."""

from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import json
from hashlib import sha256
import numpy as np
from motion783_sweep import OUT, BODY, K, foot, prop, read, SRC, MODEL, TARGET, ev, D
import motion712_melee as kin
import motion742_check as audit
from motion434_screen import fk
from motion430_fist import intersections, candidates, surface, deform


def run():
    raw, d, a = read(SRC / "amemori_sumiha.glb")
    assert sha256(raw).hexdigest() == MODEL
    file = BODY / f"{K}_117.npz"
    q = dict(np.load(file))
    assert np.allclose(q["hip"][0], q["hip"][-1]) and len(q) == 59
    m, dm = fk(d, a, q)
    with patch.multiple(kin.design, OUT=BODY, CLIPS=(K,), prop=prop):
        kin.measure(d, a)
    marks = q["origin"] + q["rotation"] @ prop.mark(K)
    with patch.object(ev, "prop", prop):
        mm = 1000 * ev.target_distance(K, q, TARGET)
    result = dict(
        sha=sha256(file.read_bytes()).hexdigest(),
        aim=TARGET.tolist(),
        contact=marks[56].tolist(),
        distance_to_old_mm=mm.tolist(),
        marker_delta_mm=1000 * np.linalg.norm(marks[56] - TARGET),
    )
    print("target", mm[56], result["marker_delta_mm"], flush=True)
    f = np.arange(117) / 4
    for side, s in [("Left", 1), ("Right", -1)]:
        p = foot(f, s)
        locked = (p == 0) | (p == 1)
        v = m[side + "Foot"][:, :3, 3]
        drift = np.linalg.norm(v - v[0] - np.outer(p, [0, 0, D]), axis=1)
        tri, names, groups, pts = surface(d, a, side)
        bad = []
        for i in [0, 14, 28, 42, 52, 56, 60, 68, 80, 96, 116]:
            v = deform(groups, {k: dm[k][i] for k in groups}, len(pts))
            if intersections(v, tri, names, candidates(v, tri)):
                bad.append(i)
        result[side] = dict(
            plant_mm=float(drift[locked].max() * 1000), finger_intersections=bad
        )
        print(side, result[side], flush=True)
    (OUT / "verify.json").write_text(json.dumps(result, indent=1))
    cache = audit.sk.ART / "motion430/skin"
    assert all(
        (
            cache / ("raster_" + sha256(audit.sk.C.encode()).hexdigest()[:12] + ext)
        ).is_file()
        for ext in [".c", ".dll"]
    )
    with TemporaryDirectory(dir=OUT) as tmp:
        dst = Path(tmp)
        (dst / "body").mkdir()
        (dst / "body" / file.name).hardlink_to(file)
        np.savez(dst / "body" / f"{K}_30.npz", **{k: v[::4] for k, v in q.items()})
        with (
            patch.multiple(audit, OUT=dst, prop=prop),
            patch.object(audit.body, "CLIPS", (K,)),
        ):
            audit.run((K,))
        for key in ("skin.json", "hands.jpg"):
            (OUT / key).write_bytes((dst / key).read_bytes())


if __name__ == "__main__":
    run()
