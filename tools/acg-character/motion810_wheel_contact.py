"""Compare matched arm crossings and grip distance on the uncovered skin."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"

import base64
from hashlib import sha256
from time import perf_counter

from motion810_grips import (
    RESULT,
    HOME,
    OUT,
    STAGE,
    m,
    np,
    pose,
    group,
    read,
    write,
    load,
)
from motion434_screen import fk, skin_mesh
from motion742_check import linear
from motion732_skin import regions, hits
import motion431_contact as distance


def check():
    start = perf_counter()
    dll = distance.CACHE / (
        "distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll"
    )
    assert dll.is_file()
    measure = distance.binary()
    doc, a = load()
    js = (STAGE / "studio.js").read_text("utf8")
    clips = {c["name"]: c for c in doc["animations"]}
    names, x, _, _, faces, j, w = skin_mesh(doc, a)
    skin = linear(names, x, j, w)
    blocks, tests = regions(names, faces, j, w, x)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    sets = []
    for side in ("Left", "Right"):
        ids = np.array(
            [
                n.startswith(side)
                and any(
                    f in n
                    for f in ("Hand", "Thumb", "Index", "Middle", "Ring", "Little")
                )
                for n in labels
            ]
        )
        sets.append(faces[ids[faces].all(1)])
    f = np.ascontiguousarray(np.vstack(sets), np.int32)
    g = np.ascontiguousarray(np.repeat([0, 1], [len(b) for b in sets]), np.int32)
    groups = {}
    reports = {}
    for row in read(RESULT / "trial.json"):
        k = row["clip"]
        if "_whirlwind_" in k:
            continue
        tag = row["camera"]
        if tag not in groups:
            groups[tag] = group(js, tag)[2]
        part = groups[tag]["parts"][row["held"]]
        v = (
            np.frombuffer(base64.b64decode(part["position"]), "<f4")
            .reshape(-1, 3)
            .astype(float)
        )
        tri = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
        p = RESULT / row["file"]
        assert m.digest(p) == row["source"]
        q = dict(np.load(p))
        if row["grip_parent"] == "809c":
            old = pose(doc, a, clips[k])
        else:
            path = HOME / row["grip_parent"] / row["file"]
            assert m.digest(path) == row["grip_source"]
            old = dict(np.load(path))
        idx = {0, len(q["time"]) // 2, len(q["time"]) - 1}
        idx.update(int(e * 4) for e in row["events"])
        if k.endswith("_front"):
            idx.add(52)
        report = reports[k] = dict(ticks=sorted(idx), source=row["source"])
        for label, raw in (("before", old), ("after", q)):
            _, delta = fk(doc, a, raw)
            flags = {}
            distances = {}
            for i in sorted(idx):
                mat = np.stack([delta[n][i, :3].T for n in names]).reshape(-1, 3)
                pts = skin @ mat
                for name, count in hits(pts, blocks, tests).items():
                    flags.setdefault(name, {})[i] = int(count)
                pts = np.ascontiguousarray(
                    (pts - q["origin"][i]) @ q["rotation"][i], float
                )
                gap = np.min(
                    [
                        measure(pts, f, g, tri[n : n + 168], 2)[:, 0]
                        for n in range(0, len(tri), 168)
                    ],
                    axis=0,
                )
                distances[i] = (1000 * np.sqrt(gap)).tolist()
            report[label] = dict(flags=flags, palm_distance_mm=distances)
        print(
            k,
            len(idx),
            report["before"]["flags"],
            report["after"]["flags"],
            round(max(max(v) for v in report["after"]["palm_distance_mm"].values()), 3),
            flush=True,
        )
    write(OUT / "grip-skin.json", dict(seconds=perf_counter() - start, clips=reports))


if __name__ == "__main__":
    check()
