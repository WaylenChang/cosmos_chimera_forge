"""Compare the inherited underarm folds and string contact near the release window."""

import json
from motion709_arms import (
    setup,
    prop,
    patched,
    OUT,
    skin_mesh,
    np,
    projector,
    test,
    R,
)
from motion709_view import collide
from motion445_skin import classify
from motion439_grip import bar, CORD, mechanism
from scipy.spatial.transform import Slerp


def run():
    doc, arr, inv, pose, sources = setup()
    names, x, n, c, f, j, w = skin_mesh(doc, arr)
    tags = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    label = np.array([classify(k) for k in tags])
    upper = f[((tags[f] == "LeftUpperArm") & (abs(x[f, 0]) > 0.220)).all(1)]
    torso = f[(label[f] == "Trunk").any(1)]
    dist = np.linalg.norm(
        x[upper] - np.linalg.inv(inv["LeftUpperArm"])[:3, 3], axis=2
    ).max(1)
    groups = [upper, upper[dist > 0.135], upper[dist > 0.17]]
    pts = projector(x, j, w, len(names))
    handmask = np.isin(label, ["Left", "Right"])
    scope = f[handmask[f].any(1)]
    ids, local = np.unique(scope, return_inverse=True)
    local = local.reshape(scope.shape)
    hproj = projector(x[ids], j[ids], w[ids], len(names))
    report = {}
    for k, (t, q) in sources.items():
        bow = prop(k)
        release = bow["release"].argmax()
        if release == 0 and k not in ("chr_bow_notch", "chr_bow_2h_draw"):
            continue
        report[k] = {}
        for which, state in [("707", q), ("709", patched(k, q, t))]:
            m = pose(state, 4)

            def matrices(i):
                return np.stack([(m[b][i] @ inv[b])[:3] for b in names])

            found = {}
            if release == 0:
                for i in range(25 if k.endswith("notch") else 6):
                    v = pts(matrices(i * 4))
                    count = [test(v[g], v[torso]) for g in groups]
                    if sum(count):
                        found[str(i)] = count
            else:
                interp = Slerp(np.arange(len(t)), R.from_matrix(bow["rotation"]))
                for i in range((release - 3) * 4, (release + 2) * 4 + 1):
                    v = hproj(matrices(i))
                    tm = i / 4
                    draw = np.interp(tm, np.arange(len(t)), bow["draw"])
                    origin = np.array(
                        [np.interp(tm, np.arange(len(t)), a) for a in bow["origin"].T]
                    )
                    V = (v - origin) @ interp(tm).as_matrix()
                    mech = mechanism(draw)
                    for limb in ["upper", "lower"]:
                        p, _, ix = bar(mech[limb], mech["nock"], CORD, [0, 0, 0])
                        crossed = collide(V, local, p, ix)
                        if crossed:
                            found[str(tm) + limb] = crossed
            report[k][which] = found
        print(k, [len(v) for v in report[k].values()], flush=True)
    (OUT / "close.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run()
