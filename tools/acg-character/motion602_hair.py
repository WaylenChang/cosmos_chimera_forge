"""Check 601 greatsword against dynamic hair and accessories on every 30 Hz step."""

import base64
import json
import numpy as np
import motion549_hair as replay
import motion601_stage as stage
import motion588_prop as tool
from motion430_stage import require


def run(key, room=stage):
    # The original hair reader is private to this single-room diagnostic process.
    replay.stage = room
    replay.STAGE = room.STAGE
    replay.NAME = key
    replay.OUT = room.OUT.parent / "motion602" / key
    replay.OUT.mkdir(parents=True, exist_ok=True)
    before = "const axe=v.kit542?.axe;"
    replay.PROBE = (
        replay.START.replace("chr_atk_axe_hammer_2h_front", key)
        .replace("n!==33", "n!==" + str(room.LENGTHS[key] - 1))
        .replace(before, "const axe=v.kit601?.blade;")
    )
    require(before in replay.START, "reader version")
    prior = sorted(p.parent for p in replay.OUT.glob("take*/run.json"))
    folder = prior[-1] if prior else replay.capture()
    rows = json.loads((folder / "run.json").read_bytes())
    view = json.loads((room.OUT / "views" / (key + ".json")).read_bytes())["frames"]
    require(len(view) == len(rows) == room.LENGTHS[key] - 1, "steps")
    pins = json.loads(room.META.read_bytes())["inputs"]
    for k, v in json.loads((folder / "served.json").read_bytes()).items():
        require(pins[k.replace("-astra_fit", "")] == v, k)

    def read(s, d):
        return np.frombuffer(base64.b64decode(s, validate=True), dtype=d)

    group = []
    faces = []
    n = 0
    mesh = rows[0]["topology"]
    for item in mesh:
        ix = read(item["indices"], "<u4").astype(int).reshape(-1, 3)
        require(ix.max() < item["count"], "head index")
        faces.append(ix + n)
        group.append(np.full(len(ix), ["Hair", "Ornament"].index(item["kind"])))
        n += item["count"]
    faces = np.concatenate(faces)
    group = np.concatenate(group)
    require(
        len(mesh) == 98 and np.array_equal(np.bincount(group), [78480, 109400]),
        "head topology",
    )
    abc = read(rows[0]["axeindex"], "<u4")
    xyz, _, tri = tool.geometry()
    require(np.array_equal(abc, tri.ravel()), "triangle order")
    base = read(rows[0]["axepoints"], "<f4").reshape(-1, 3)
    require(np.allclose(xyz, base, atol=1e-6), "geometry drift")
    triangles = base[tri].astype(float)
    high = np.min(triangles[:, :, 1], axis=1) > 0.2
    checks = []
    for i, (r, v) in enumerate(zip(rows, view, strict=True)):
        require(
            i == r["j"]
            and abs(r["t"] - i / 30) < 1e-5
            and np.allclose(r["pose"], v["objects"]["blade"], atol=1e-6),
            "mount",
        )
        p = (
            np.fromfile(folder / f"pose_{i}.bin", dtype="<f4")
            .reshape(-1, 3)
            .astype(float)
        )
        require(len(p) == n and np.isfinite(p).all(), "stream")
        for name, q in [("guard", triangles[~high]), ("blade", triangles[high])]:
            result = replay.pair(p, faces, group, q.astype(float).reshape(-1, 3, 3), 2)
            for region, (d, _, _, hits) in zip(
                ["hair", "ornament"], result, strict=True
            ):
                checks.append(
                    dict(
                        step=i,
                        part=name,
                        region=region,
                        lower_mm=np.sqrt(d) * 1000,
                        pairs=int(hits),
                    )
                )
    record = dict(
        folder=folder.name,
        steps=len(rows),
        pairs=sum(x["pairs"] for x in checks),
        meshes=len(mesh),
        vertices=n,
        checks=checks,
    )
    (replay.OUT / "summary.json").write_text(json.dumps(record, indent=2))
    print(record["pairs"], n, len(checks))


if __name__ == "__main__":
    for k in stage.LABELS:
        run(k)
