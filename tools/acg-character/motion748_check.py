"""Check the single occupied socket, trigger, spare palm and actual 428 surface."""

from hashlib import sha256
import json
from PIL import Image, ImageDraw
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.sparse import csr_matrix
import motion430_skin as sk
import motion431_contact as distance
from motion430_fist import surface, deform, intersections, candidates
from motion732_skin import regions, hits, fk, skin_mesh
from motion748_body import rig, OUT, require
from motion748_props import KEYS, weapon


def linear(names, x, j, w):
    i, m = np.nonzero(w)
    b = j[i, m].astype(int)
    idx = ((b * 4)[:, None] + np.arange(4)).ravel()
    data = (w[i, m, None] * np.column_stack([x[i], np.ones(len(i))])).ravel()
    return csr_matrix((data, (np.repeat(i, 4), idx)), shape=(len(x), len(names) * 4))


def load_poses(d, a, k):
    path = OUT / "body" / f"{k}_93.npz"
    seq = dict(np.load(path))
    coarse = dict(np.load(OUT / "body" / f"{k}_24.npz"))
    require(
        all(
            np.array_equal(v[::4] if v.shape[:1] == (93,) else v, coarse[b])
            for b, v in seq.items()
        ),
        "native",
    )
    require(not any(b.startswith("left_") for b in seq), "off-hand tool")
    core = json.loads((rig.h.BASE / "motion429/rig.json").read_bytes())["core"]
    require(all(seq[b].shape == (93, 4) for b in core), "53 channels")
    for b in core:
        require(abs(seq[b][0] @ seq[b][-1]) > 1 - 0.00001, "return")
    m, delta = fk(d, a, seq)
    mount = m["RightHand"] @ seq["mount"]
    axis = mount[:, :3, 2]
    muzzle = mount[:, :3, 3] + mount[:, :3, :3] @ weapon(k).MUZZLE
    error = max(
        np.max(np.abs(mount[:, :3, 3] - seq["origin"])),
        np.max(abs(mount[:, :3, :3] - seq["rotation"])),
    )
    require(error < 1e-5 and np.max(abs(muzzle - seq["muzzle"])) < 1e-5, "mount drift")
    ray = seq["target"] - muzzle[44]
    miss = np.linalg.norm(np.cross(ray, axis[44]))
    require(axis[44, 2] > 0.99 and miss < 0.0001, "wire")
    values = {
        b: float(
            np.degrees(
                (R.from_quat(seq[b][1:]) * R.from_quat(seq[b][:-1]).inv()).magnitude()
            ).max()
        )
        for b in core
    }
    info = dict(
        sha=sha256(path.read_bytes()).hexdigest(),
        geometry=KEYS[k],
        max_mount_error=float(error),
        miss_mm=1000 * miss,
        muzzle_m=muzzle[44].tolist(),
        direction=axis[44].tolist(),
        peak_step_deg=max(values.values()),
        peak_bone=max(values, key=values.get),
        elbow=m["RightLowerArm"][44, :3, 3].tolist(),
        aim_m=seq["target"].tolist(),
        skin={},
        tool={},
        fingers={},
        trigger_mm={},
        contact_mm={},
    )
    return seq, m, delta, mount, info


def run():
    raw, d, a = rig.read(rig.SOURCE)
    require(sha256(raw).hexdigest() == rig.h.MODEL, "428")
    names, x, _, col, f, j, w = skin_mesh(d, a)
    blocks, checks = regions(names, f, j, w, x)
    labels = np.array(names)[j[np.arange(len(j)), w.argmax(1)]]
    A = linear(names, x, j, w)
    ix = np.asarray(f, dtype=np.int32)
    groups = np.zeros(len(f), np.int32)
    for n, digit in enumerate(rig.h.DIGITS, 1):
        groups[np.char.startswith(labels, "Right" + digit)[f[:, 0]]] = n
    require(
        (
            distance.CACHE
            / ("distance_" + sha256(distance.C.encode()).hexdigest()[:12] + ".dll")
        ).exists(),
        "library",
    )
    check = distance.binary()
    draw = sk.renderer()
    sk.W = sk.H = 215
    sheets = Image.new("RGB", (6 * sk.W, 6 * sk.H))
    revision = {}
    for row, k in enumerate(KEYS):
        q, m, delta, M, r = load_poses(d, a, k)
        revision[k] = r
        p, c, g = weapon(k).geometry()["gun"]
        triangles = p[g]
        trig = triangles[
            (
                (abs(triangles[:, :, 0]) < 0.0031)
                & (triangles[:, :, 1] > 0.021)
                & (triangles[:, :, 1] < 0.055)
                & (triangles[:, :, 2] > 0.033)
                & (triangles[:, :, 2] < 0.041)
            ).all(1)
        ]
        require(len(trig) > 0, "trigger")
        view = [0, 7, 10, 11, 13, 18]
        low = p.min(0) - 0.021
        high = p.max(0) + 0.021
        for i in range(93):
            v = A @ np.stack([delta[b][i, :3].T for b in names]).reshape(-1, 3)
            test = hits(v, blocks, checks)
            if test:
                r["skin"][i] = {b: int(t) for b, t in test.items()}
            o = M[i, :3, 3]
            rot = M[i, :3, :3]
            local = np.ascontiguousarray((v - o) @ rot, dtype=float)
            chosen = np.arange(len(f))
            for ax in np.argsort(high - low):
                z = local[:, ax]
                b = z >= low[ax]
                e = z <= high[ax]
                u, y, lst = ix[chosen].T
                chosen = chosen[(b[u] | b[y] | b[lst]) & (e[u] | e[y] | e[lst])]
            fc = ix[chosen]
            group = groups[chosen]
            samples = np.array(
                [
                    check(local, fc, group, sub, 6)
                    for sub in np.array_split(
                        triangles, int(np.ceil(len(triangles) / 168))
                    )
                ]
            )
            for count in samples:
                for joint in np.flatnonzero(count[:, 3]):
                    r["tool"].setdefault(i, []).append(
                        str(labels[fc[int(count[joint, 1]), 0]])
                    )
            if i in (0, 28, 38, 40, 42, 44, 46, 48, 50, 55, 92):
                r["contact_mm"][i] = (
                    np.sqrt(samples[:, :, 0].min(0)[1:]) * 1000
                ).tolist()
                r["trigger_mm"][i] = float(
                    1000 * np.sqrt(check(local, fc, group, trig, 6)[2, 0])
                )
            if i % 4 == 0 and i // 4 in view:
                V = np.vstack([v, o + p @ rot.T])
                C = np.vstack([col, 255 * c.clip(0, 1) ** 0.45])
                faces = np.ascontiguousarray(np.vstack([f, g + len(v)]), dtype=np.int32)
                a0, b0, c0 = V[faces].transpose(1, 0, 2)
                norms = sk.unit(
                    np.stack(
                        [
                            np.bincount(
                                faces.ravel(), np.repeat(z, 3), minlength=len(V)
                            )
                            for z in np.cross(b0 - a0, c0 - a0).T
                        ],
                        axis=1,
                    )
                )
                for u, (across, depth, ctr, width) in enumerate(
                    [
                        ([0.82, 0, 0.57], [-0.57, 0.05, 0.82], [0, 0.82, 0.19], 1.92),
                        ([0, 0, 1], [-1, 0.1, 0], [0, 1.18, 0.29], 1.42),
                        (rot[:, 2], -rot[:, 0], o + rot @ [0, 0.02, 0.018], 0.239),
                    ]
                ):
                    tile = sk.tile(
                        draw, V, norms, (None, faces, C), across, depth, ctr, width
                    )
                    ImageDraw.Draw(tile).text(
                        (4, 5),
                        KEYS[k] + f" k{i // 4}",
                        fill="yellow" if i == 44 else "white",
                    )
                    sheets.paste(
                        tile, (view.index(i // 4) * sk.W, (3 * row + u) * sk.H)
                    )
        print(
            k,
            "skin",
            len(r["skin"]),
            "tool",
            list(r["tool"].items())[:3],
            "trigger",
            r["trigger_mm"][44],
            flush=True,
        )
        sheets.save(OUT / "views.jpg", quality=94)
        (OUT / "audit.json").write_text(json.dumps(revision, indent=1))
        for side in rig.h.SIDES:
            faces, lb, grp, rest = surface(d, a, side)
            for i in (0, 28, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 60, 72, 92):
                v = deform(grp, {k: v[i] for k, v in delta.items()}, len(rest))
                found = intersections(v, faces, lb, candidates(v, faces))
                if found:
                    r["fingers"][f"{side}_{i}"] = dict(found)
        (OUT / "audit.json").write_text(json.dumps(revision, indent=1))
    require(
        all(
            not any(r[t] for t in ("tool", "skin", "fingers"))
            for r in revision.values()
        ),
        "crossings",
    )


if __name__ == "__main__":
    run()
