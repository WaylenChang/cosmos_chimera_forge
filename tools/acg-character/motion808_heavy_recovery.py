"""Recheck only the two axe rush takes against the previous +7 recovery."""

import os
import ctypes
import json
import base64


def priority():
    os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    handle = ctypes.c_void_p(k.GetCurrentProcess())
    assert k.SetPriorityClass(handle, 0x4000)
    assert k.GetPriorityClass(handle) == 0x4000


def main():
    priority()
    import motion808_heavy as edit
    from motion808_heavy import h, OUT, np
    from motion808_heavy_check import (
        skin_fk,
        skin_mesh,
        linear,
        regions,
        hits,
        classify,
        test,
    )

    old = OUT / "recovery7"

    def read(p):
        return json.loads(p.read_bytes())

    receipt = read(old / "skin.json")
    recovery = read(old / "recovery.json")
    rows, doc, arr = edit.inputs()
    fresh = read(OUT / "trial.json")
    last = read(old / "trial.json")
    assert len(receipt) == len(last) == len(fresh) == len(rows) == 13
    names, x, _, _, faces, j, w = skin_mesh(doc, arr)
    main = j[np.arange(len(j)), w.argmax(1)]
    labels = np.array(names)[main]
    region = np.array([classify(s) for s in names])[main]
    body = faces[
        (
            np.isin(region, ["LeftLeg", "RightLeg", "Trunk", "Head"])
            | np.char.endswith(labels, "Arm")
        )[faces].any(1)
    ]
    trunk = faces[(region[faces] == "Trunk").any(1)]
    arms = {}
    for s, sign in [("Left", 1), ("Right", -1)]:
        far = (labels == s + "UpperArm") & (
            (x[:, 0] - h.b[s + "UpperArm"][0, 3]) * sign > 0.063
        )
        arms[s] = faces[far[faces].all(1)]
    deform = linear(names, x, j, w)
    blocks, checks = regions(names, faces, j, w, x)
    corrected = {}
    for r, new, prev in zip(rows, fresh, last):
        key = r["clip"]
        assert key == new["clip"] == prev["clip"]
        assert h.m.digest(OUT / new["file"]) == new["source"]
        assert h.m.digest(old / prev["file"]) == prev["source"]
        if not (r["held"] == "axe" and key.endswith("_dash")):
            assert prev == new
            continue
        before = dict(np.load(old / r["file"]))
        after = dict(np.load(OUT / r["file"]))
        changed = [
            i
            for i in range(len(after["time"]))
            if any(
                not np.array_equal(before[name][i], after[name][i]) for name in after
            )
        ]
        assert min(changed) > 140 and max(changed) < 160
        picks = sorted(set(changed) | set(range(148, 161)))
        part = h.kit[r["camera"]]["parts"][r["held"]]
        v = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
        tri = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
        low, high = v.min(0), v.max(0)
        result = {"ticks": [i / 4 for i in picks]}
        for version, source in [
            ("807B", dict(np.load(h.OUT / r["file"]))),
            ("808", after),
        ]:
            q = {name: a[picks] for name, a in source.items()}
            _, delta = skin_fk(doc, arr, q)
            flags = {}
            for idx, tick in enumerate(picks):
                points = deform @ np.stack(
                    [delta[n][idx, :3] for n in names], 0
                ).transpose(0, 2, 1).reshape(-1, 3)
                issue = {
                    name: int(n) for name, n in hits(points, blocks, checks).items()
                }
                for s in h.SIDES:
                    n = test(points[arms[s]], points[trunk])
                    if n:
                        issue[s + " upper"] = int(n)
                local = (points - q["origin"][idx]) @ q["rotation"][idx]
                candidates = body
                for axis in (0, 2, 1):
                    coord = local[:, axis][candidates]
                    candidates = candidates[
                        (coord.min(1) <= high[axis]) & (coord.max(1) >= low[axis])
                    ]
                for label in np.unique(labels[candidates[:, 0]]):
                    t = candidates[labels[candidates[:, 0]] == label]
                    n = test(local[t], tri)
                    if n:
                        issue[str(label)] = n
                if issue:
                    flags[str(tick / 4)] = issue
                if tick % 4 == 0:
                    assert not issue and str(tick // 4) not in receipt[key][version]
            result[version] = flags
            scoped = {k: v for k, v in flags.items() if 37 <= float(k) <= 41}
            if version == "807B":
                assert scoped == recovery[key][version]
            recovery[key][version] = scoped
        corrected[key] = result
        print(key, result, flush=True)
    assert len(corrected) == 2
    h.write(OUT / "corrected-axe.json", corrected)
    for k, d in corrected.items():
        for t, issues in d["808"].items():
            for name, n in issues.items():
                assert n <= d["807B"].get(t, {}).get(name, 0), (k, t, name, n)
    h.write(OUT / "skin.json", receipt)
    h.write(OUT / "recovery.json", recovery)


if __name__ == "__main__":
    main()
