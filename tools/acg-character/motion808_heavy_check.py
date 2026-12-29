"""Screen the fitted bare skin and mounted head around 808 impact events."""

import base64
import motion808_heavy as edit
from motion808_heavy import np, h, OUT
from motion434_screen import fk as skin_fk, skin_mesh
from motion445_skin import classify, test
from motion742_check import linear
from motion732_skin import regions, hits


def main():
    rows, doc, arr = edit.inputs()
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
    blocks, checks = regions(names, faces, j, w, x)
    deform = linear(names, x, j, w)
    results = {}
    seen = {}
    for r in rows:
        k = r["clip"]
        part = h.kit[r["camera"]]["parts"][r["held"]]
        v = np.frombuffer(base64.b64decode(part["position"]), "<f4").reshape(-1, 3)
        tri = v[np.frombuffer(base64.b64decode(part["index"]), "<u2").reshape(-1, 3)]
        low, high = v.min(0), v.max(0)
        picks = [0, *range(r["event"] - 13, r["event"] + 14), r["frames"]]
        report = dict(ticks=picks)
        for version, folder in [("807B", h.OUT), ("808", OUT)]:
            q = {
                key: a[np.array(picks) * 4]
                for key, a in np.load(folder / r["file"]).items()
            }
            _, delta = skin_fk(doc, arr, q)
            mats = (
                np.stack([delta[n][:, :3] for n in names], 1)
                .transpose(0, 1, 3, 2)
                .reshape(len(picks), -1, 3)
            )
            flags = {}
            for i, mat in enumerate(mats):
                # Compatibility IDs and unchanged keys can have identical poses.
                # Reuse only an exact match to this run's skin and tool inputs.
                identity = (
                    mat.tobytes(),
                    v.tobytes(),
                    tri.tobytes(),
                    q["origin"][i].tobytes(),
                    q["rotation"][i].tobytes(),
                )
                if identity in seen:
                    if seen[identity]:
                        flags[picks[i]] = seen[identity]
                    continue
                points = deform @ mat
                issue = {key: int(n) for key, n in hits(points, blocks, checks).items()}
                for s in h.SIDES:
                    n = test(points[arms[s]], points[trunk])
                    if n:
                        issue[s + " upper"] = int(n)
                local = (points - q["origin"][i]) @ q["rotation"][i]
                candidates = body
                for axis in (0, 2, 1):
                    coord = local[:, axis][candidates]
                    candidates = candidates[
                        (coord.min(1) <= high[axis]) & (coord.max(1) >= low[axis])
                    ]
                if len(candidates):
                    n = test(local[candidates], tri)
                    if n:
                        issue["tool"] = int(n)
                seen[identity] = issue
                if issue:
                    flags[picks[i]] = issue
            report[version] = flags
        results[k] = report
        print(k, report["807B"], report["808"], flush=True)
        h.write(OUT / "skin.json", results)
    assert len(results) == 13
    for k, d in results.items():
        for tick, issues in d["808"].items():
            for key, count in issues.items():
                assert count <= d["807B"].get(tick, {}).get(key, 0), (
                    k,
                    tick,
                    key,
                    count,
                )


if __name__ == "__main__":
    main()
