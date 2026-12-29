"""Compare visible sleeve markers with verified 773 samples. No images stored."""

from pathlib import Path
import csv, json, hashlib
import numpy as np

p = Path(__file__).resolve().parents[2] / "Art/_incoming"
out = p / "motion778"
out.mkdir(exist_ok=True)
# Native upper sleeve, visible bend, grip patch. Unknowns remain None.
raw = {
    "project": (
        [560, 370],
        2,
        30,
        "818e5f8ff8ab4c5df6fcf9df75813362",
        [
            (10, [215, 148], [263, 168], [290, 217]),
            (11, [212, 146], [256, 157], [305, 197]),
            (12, [208, 147], [253, 156], [315, 193]),
            (13, None, None, None),
            (14, None, None, None),
            (16, None, None, None),
            (18, None, None, None),
        ],
    ),
    "flurry": (
        [162, 128],
        3,
        60000 / 1001,
        "1972672951dc72ca977ea8d7ac4f1f4b",
        [
            (148, [198, 142], [222, 156], [259, 155]),
            (150, [192, 151], [213, 164], [243, 165]),
            (153, [184, 163], [207, 178], [228, 187]),
            (155, [183, 159], [202, 171], [221, 178]),
            (161, None, None, None),
            (165, None, None, None),
            (170, None, None, None),
            (172, None, None, None),
            (174, None, None, None),
            (180, None, None, None),
            (186, None, None, None),
        ],
    ),
}
result = {
    "scope": "Native pixels +Y down. S is the visible proximal sleeve centre, not a joint centre. E is the bend outline and G the grip patch. +/-6 native px for project, +/-3 px for flurry. Ratios use vertical S-E drop divided by projected S-E length. Compare direction only. Apparent right arm may be the leading grip in flurry. No registration to 3D or matched contact angle.",
    "flurry_limit": "Upper right enemy obscures shoulder and both grips during thrust. Sparks by 172. Blue sleeve near 174-184 is visible, but shoulder and hand identity uncertain. The black shaft belongs to the enemy.",
    "project_limit": "Target upper left. Shield hides shoulder root. Sleeve emerges 10-12. HUD, back gear and flash interrupt chain before energy separates. Not direct melee evidence.",
}
for tag, (xy, scale, fps, video, rows) in raw.items():
    samples = []
    for f, *j in rows:
        r = dict(frame=f, sec=f / fps, S=None, E=None, G=None)
        if j[0]:
            pts = np.array(xy) + np.array(j) / scale
            r.update(zip("SEG", pts.round(2).tolist()))
            a = pts[1] - pts[0]
            r["down"] = float(a[1] / np.linalg.norm(a))
        samples.append(r)
    result[tag] = dict(
        video="https://img.gamewith.jp/common_movies/" + video + ".mp4", samples=samples
    )
metrics = json.loads((p / "motion740/E/metrics.json").read_bytes())
for row in csv.DictReader((p / "motion773/actions.csv").open(encoding="utf-8-sig")):
    k = row["clip"]
    if k not in ("chr_atk_spear_2h_ranged", "chr_atk_spear_2h_front"):
        continue
    sha = hashlib.sha256((p / f"motion740/E/body/{k}.npz").read_bytes()).hexdigest()
    assert row["source_npz_sha256"] == sha
    a = metrics[k]["Right"]
    event = 12 if k.endswith("front") else 14
    samples = []
    for i in range(event - 4, event + 5):
        s, e, w = [np.array(a[t][4 * i]) for t in "SEW"]
        v = s - e
        samples.append(
            dict(
                frame=i,
                S=s.tolist(),
                E=e.tolist(),
                W=w.tolist(),
                mm=v[1] * 1000,
                world=v[1] / np.linalg.norm(v),
                rear_projection=v[1] / np.linalg.norm(v[:2]),
            )
        )
    result[k] = dict(source=sha, event=event, samples=samples)
    print(k, samples[4])
(out / "comparison.json").write_text(json.dumps(result, indent=2))
