"""Check 807B and 808 finger and palm skin in each actual held-object frame."""

from motion808_shield import BEFORE, OUT, TRIAL, read, write, digest, load, fk, np
from motion807_shield_check import linear, skin_mesh


def main():
    d, a = load()
    names, x, _, _, _, j, w = skin_mesh(d, a)
    labels = np.array(names)[j[np.arange(len(w)), w.argmax(1)]]
    control = {r["clip"]: r for r in read(TRIAL)}
    samples = {}
    for side, prefix in (("Right", ""), ("Left", "left_")):
        digits = ("Thumb", "Index", "Middle", "Ring", "Little")
        finger = np.array(
            [b.startswith(side) and any(t in b for t in digits) for b in labels]
        )
        hand = (labels == side + "Hand") | finger
        assert all(any(b.startswith(side + t) for b in labels) for t in digits)
        skin = linear(names, x[hand], j[hand], w[hand])
        rows = {}
        for r in read(OUT / "trial.json"):
            k = r["clip"]

            def local(folder, row):
                p = folder / row["file"]
                assert digest(p) == row["source"]
                q = dict(np.load(p))
                nodes, delta = fk(d, a, q)
                world = nodes[side + "Hand"] @ q[prefix + "mount"]
                poses = (
                    np.stack([delta[b][:, :3] for b in names], 1)
                    .transpose(0, 1, 3, 2)
                    .reshape(len(world), -1, 3)
                )
                return np.stack(
                    [
                        (skin @ mat - M[:3, 3]) @ M[:3, :3]
                        for mat, M in zip(poses, world)
                    ]
                )

            diff = np.linalg.norm(local(BEFORE, control[k]) - local(OUT, r), axis=2)
            rows[k] = dict(
                samples=len(diff),
                finger=float(diff[:, finger[hand]].max()),
                palm=float(diff[:, ~finger[hand]].max()),
                source=r["source"],
            )
        samples[side] = dict(
            fingers=int(finger.sum()), palm=int(hand.sum() - finger.sum()), clips=rows
        )
        print(
            side,
            samples[side]["fingers"],
            samples[side]["palm"],
            sum(r["samples"] for r in rows.values()),
            max(r["finger"] for r in rows.values()),
            max(r["palm"] for r in rows.values()),
            flush=True,
        )
    write(OUT / "hands.json", samples)
    assert all(
        r["finger"] < 1e-6 for data in samples.values() for r in data["clips"].values()
    )


if __name__ == "__main__":
    main()
