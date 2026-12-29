"""808 dual blade timing. Use the verified 807B poses and fixed 120 Hz sample grid."""

import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"

from motion807_dual import ART, OUT as SOURCE, m, read, write, np, HANDS, fk
from scipy.interpolate import PchipInterpolator as Curve
from scipy.spatial.transform import Rotation, Slerp

OUT = ART / "motion808/dual"
BASE = ART / "motion797/room807b"
STAGE = ART / "astraArt18/fitting/motion807b"
PREFIX = ("chr_atk_melee_front_", "chr_atk_melee_sweep_", "chr_atk_dash_")


def load():
    pins = read(STAGE / "807.json")["inputs"]
    for name, pin in ((m.MODEL, "37fb9a76"), ("studio.js", "924da69c")):
        assert pins[name].startswith(pin) and m.digest(STAGE / name) == pins[name]
    _, doc, a = m.read(STAGE / m.MODEL)
    return doc, a


def probe(q, side):
    p = "left_" if side == "Left" else ""
    return q[p + "origin"] + 0.3797 * q[p + "rotation"][:, :, 1]


def pulse(q, e, side, finish):
    # Equal clock intervals in the source may have very unequal travel.
    # Design the approach and release in arc length, then recover the local
    # sample time. Each side of impact has its own tangent at the event.
    t = np.arange(-24, 25) / 4
    tip = probe(q, side)[4 * e - 24 : 4 * e + 25]
    arc = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(tip, axis=0), axis=1))]
    distance = Curve(t, arc)
    at = Curve(arc, t)
    # Heavy last accent. Preserve the approach and end of the recovery.
    lag = 1.0 if finish else 0.82
    lead = np.array([0, 0.21, 0.63, 1.05, 0.93, 0.265, 0]) * lag
    drag = np.array([0, 0.31, 0.57, 0.41, 0.12, 0, 0]) * (1 if finish else 0.72)
    knots = np.arange(7)
    before = Curve(knots - 6, distance(knots - 6 - lead))(t[:24])
    after = Curve(knots, distance(knots - drag))(t[24:])
    timing = at(np.r_[before, after]) - t
    timing[[0, 24, 48]] = 0
    return t, timing


def author(doc, a, q, row):
    out = q.copy()
    f = np.arange(len(q["time"])) / 4
    timing = {side: f.copy() for side in ("Left", "Right", "Torso")}
    for e, side in zip(row["events"], row["sides"], strict=True):
        other = "Left" if side == "Right" else "Right"
        finish = e == row["events"][-1]
        t, shift = pulse(q, e, side, finish)
        idx = slice(e * 4 - 24, e * 4 + 25)
        timing[side][idx] += shift
        # The trunk starts uncoiling ahead of the edge. The other hand can
        # gather while the striking arm is still resisting the contact.
        timing["Torso"][idx] += 0.47 * shift
        if not finish:
            timing[other][idx] += Curve(
                [-6, -3, 0, 1, 3, 5, 6], [0, 0, 0, 0.24, 0.67, 0.13, 0]
            )(t)
    for part, phase in timing.items():
        assert np.all(np.diff(phase) > 0)
        keys = (
            ["Spine", "Chest", "UpperChest"]
            if part == "Torso"
            else [part + b for b in ("Shoulder", "UpperArm", "LowerArm", "Hand")]
        )
        changed = phase != f
        for k in keys:
            out[k] = q[k].copy()
            value = Slerp(f, Rotation.from_quat(q[k]))(phase[changed]).as_quat()
            value[(value * q[k][changed]).sum(1) < 0] *= -1
            out[k][changed] = value
    nodes, _ = fk(doc, a, out)
    for p, s in HANDS:
        mounted = nodes[s + "Hand"] @ q[p + "mount"]
        out[p + "rotation"] = mounted[:, :3, :3]
        out[p + "origin"] = mounted[:, :3, 3]
    anchors = np.r_[0, 4 * np.array(row["events"]), len(f) - 1]
    for k in q:
        if (
            k.endswith("mount")
            or k in ("hip", "time", "Hips", "Root")
            or k.endswith(("Leg", "Foot", "Toes"))
        ):
            assert np.array_equal(out[k], q[k])
        else:
            assert np.allclose(q[k][anchors], out[k][anchors], atol=1e-10, rtol=0), k
    return out


def sample(q, e, side):
    v = 120 * np.linalg.norm(np.diff(probe(q, side), axis=0), axis=1)
    return np.round(v.reshape(-1, 4).mean(1)[e - 6 : e + 6], 3).tolist()


def generate():
    doc, a = load()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, report = [], {}
    for row in read(BASE / "trial.json"):
        k = row["clip"]
        if row["folder"] != "dual" or not k.startswith(PREFIX):
            continue
        source = SOURCE / row["file"]
        assert m.digest(source) == row["source"]
        q = dict(np.load(source))
        result = author(doc, a, q, row)
        path = OUT / row["file"]
        np.savez(path, **result)
        rows.append(dict(row, source=m.digest(path)))
        events = []
        for e, side in zip(row["events"], row["sides"], strict=True):
            old, new = [sample(t, e, side) for t in (q, result)]
            events.append(dict(event=e, side=side, control=old, trial=new))
            print(k, e, old[3:9], new[3:9])
        report[k] = dict(control=row["source"], trial=rows[-1]["source"], events=events)
    assert len(rows) == len(report) == 12
    write(OUT / "velocity.json", report)
    write(OUT / "trial.json", rows)


def acceleration():
    """Compare unaveraged 120 Hz lead-in and the other hand's early travel."""
    report = {}
    for row in read(OUT / "trial.json"):
        k = row["clip"]
        item = report[k] = {}
        for root, name in ((SOURCE, "control"), (OUT, "trial")):
            q = dict(np.load(root / row["file"]))
            hits = item[name] = []
            for e, side in zip(row["events"], row["sides"], strict=True):
                i = 4 * e
                p = probe(q, side)[i - 12 : i + 1]
                speed = 120 * np.linalg.norm(np.diff(p, axis=0), axis=1)
                other = "Left" if side == "Right" else "Right"
                gather = probe(q, other)[i : i + 13]
                if name == "trial":
                    assert np.all(np.diff(speed) > 0)
                hits.append(
                    dict(
                        frame=e,
                        side=side,
                        approach_mps=speed.tolist(),
                        next_hand_m=float(
                            np.linalg.norm(np.diff(gather, axis=0), axis=1).sum()
                        )
                        if e != row["events"][-1]
                        else None,
                    )
                )
    write(OUT / "acceleration.json", report)


if __name__ == "__main__":
    generate()
    acceleration()
