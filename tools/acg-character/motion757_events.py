"""Review markers and actual planted-foot measurements on solved matrices."""

from motion757_body import b, np, sys, json, patch, OUT, BASE, prop, step, phase, DIST
import motion610_events as ev
from motion732_skin import fk
from motion429_hands import SRC, read


def run():
    clips = tuple(k for k in b.CLIPS if k in sys.argv or len(sys.argv) == 1)
    dst = OUT / "body"
    _, d, a = read(SRC / "amemori_sumiha.glb")
    refs = json.loads((BASE / "motion742/body/events.json").read_bytes())
    report = {}
    with patch.multiple(ev, OUT=dst, CLIPS=clips, prop=prop):
        hits = ev.inspect(BASE / "motion610/landmarks.json")
    for k in clips:
        q = dict(np.load(dst / f"{k}_{4 * max(b.KEY[k]) + 1}.npz"))
        m, _ = fk(d, a, q)
        f = np.arange(len(q["time"])) / 4
        record = hits[k]
        p = np.asarray(record["contact"]["face_point_m"])
        ref = np.asarray(refs[k]["contact"]["face_point_m"])
        z = step(k, f)
        record["travel_m"] = [0.0, 0.0, float(z[-1])]
        right = phase(k, f, -1)
        left = phase(k, f, 1)
        gaps = np.maximum(np.minimum(right, 1 - right), 0) * np.maximum(
            np.minimum(left, 1 - left), 0
        )
        assert np.max(abs(gaps)) < 1e-10
        plant = {}
        for side, t in [("Left", left), ("Right", right)]:
            locked = np.isin(t, [0.0, 1.0])
            feet = {}
            for label in ["Foot", "Toes"]:
                x = m[side + label][:, :3, 3]
                e = x - x[0] - np.outer(t, [0, 0, DIST[k]])
                feet[label] = np.linalg.norm(e[locked], axis=1).max() * 1000
            plant[side] = dict(
                locked=np.flatnonzero(locked).tolist(), max_slide_mm=feet
            )
            assert max(feet.values()) < 0.01
        report[k] = dict(
            plant=plant,
            travel_peak_m=z.max(),
            end_m=z[-1],
            shift_m=(p - ref).tolist(),
            shift_mm=np.linalg.norm(p - ref) * 1000,
            root_old=refs[k]["travel_m"],
        )
        print(k, "delta", (1000 * (p - ref)).round(2), "end", z[-1], flush=True)
    (dst / "events.json").write_text(json.dumps(hits, indent=1))
    (OUT / "transfer.json").write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    run()
