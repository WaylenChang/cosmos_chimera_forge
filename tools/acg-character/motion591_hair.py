"""Replay all dressed hair and ornament contacts against a deforming banner."""

import base64
import json
import numpy as np
import motion549_hair as replay
import motion586_stage as stage
from motion430_stage import require


def run(room=stage):
    # The original hair reader is private to this single-room diagnostic process.
    replay.stage = room
    replay.STAGE = room.STAGE
    replay.NAME = room.KEY
    tag = room.OUT.name[6:]
    replay.OUT = room.OUT.parent / "motion591" / tag
    replay.OUT.mkdir(parents=True, exist_ok=True)
    before = "const axe=v.kit542?.axe;"
    replay.PROBE = (
        replay.START.replace("chr_atk_axe_hammer_2h_front", room.KEY)
        .replace("n!==33", "n!==35")
        .replace(before, "const axe=v.kit586?.banner;")
        .replace(
            "return {j,t,clock,pose,positions:",
            "return {j,t,clock,pose,cloth:byteText(Float32Array.from(axe.geometry.attributes.position.array.slice(456*3))),positions:",
        )
    )
    require(
        before in replay.START and "cloth:byteText" in replay.PROBE, "reader version"
    )
    prior = sorted(p.parent for p in replay.OUT.glob("take*/run.json"))
    folder = prior[-1] if prior else replay.capture()
    rows = json.loads((folder / "run.json").read_bytes())
    view = json.loads((room.OUT / "views" / (room.KEY + ".json")).read_bytes())[
        "frames"
    ]
    require(len(view) == len(rows) == 35, "steps")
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
    require(np.array_equal(abc, np.arange(948)), "triangle order")
    base = read(rows[0]["axepoints"], "<f4").reshape(-1, 3)[:456]
    checks = []
    for i, (r, v) in enumerate(zip(rows, view, strict=True)):
        panel = read(r["cloth"], "<f4")
        require(
            i == r["j"]
            and abs(r["t"] - i / 30) < 1e-5
            and np.allclose(r["pose"], v["objects"]["banner"], atol=1e-6)
            and np.allclose(panel, v["cloth"], atol=1e-6),
            "mount",
        )
        p = (
            np.fromfile(folder / f"pose_{i}.bin", dtype="<f4")
            .reshape(-1, 3)
            .astype(float)
        )
        require(len(p) == n and np.isfinite(p).all(), "stream")
        for name, q in [
            ("pole", base[:96]),
            ("crossbar", base[96:]),
            ("panel", panel.reshape(-1, 3)),
        ]:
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
    import sys

    if sys.argv[1:] == ["594"]:
        import motion594_stage as revised

        run(revised)
    else:
        require(not sys.argv[1:], "expected 594 or no argument")
        run()
