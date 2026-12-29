"""Exact 723 input sampler clocks for a conventional six-bone overlay."""

from motion728_build import setup, OUT, P, IDLE, BLOCK, record, dash
from scipy.spatial.transform import Rotation as R, Slerp
import json
import numpy as np
from hashlib import sha256


def native(ctx, k):
    doc, arr, keys = ctx
    clip = next(c for c in doc["animations"] if c["name"] == k)
    q = {}
    t = None
    for c in clip["channels"]:
        key = doc["nodes"][c["target"]["node"]]["name"]
        path = c["target"]["path"]
        if key not in keys or (
            path != "rotation" and not (key == "Hips" and path == "translation")
        ):
            continue
        s = clip["samplers"][c["sampler"]]
        x = arr(s["input"]).ravel()
        if t is not None:
            assert np.array_equal(t, x)
        t = x
        q["hip" if path == "translation" else key] = arr(s["output"])
    source = (
        P / "motion578/body" / (k + "_prop.npz")
        if k == BLOCK
        else P / "motion529" / (k + ".npz")
    )
    raw = np.load(source)
    assert len(raw["time"]) == len(t) and np.allclose(raw["time"], t)
    q.update(time=t, origin=raw["origin"], rotation=raw["rotation"])
    return q


def main():
    ctx = setup()
    (OUT / "native").mkdir(exist_ok=True)
    data = {}
    for k in [IDLE, BLOCK, dash.DASH]:
        q = native(ctx, k)
        t = q["time"]
        initial = record(ctx, q, False)
        if k != dash.DASH:
            base = np.load(OUT / "body" / (k + ".npz"))
            out = {"time": t}
            for bone in set(base.files) - {"time"}:
                out[bone] = (
                    Slerp(base["time"], R.from_quat(base[bone]))(
                        t.clip(0, base["time"][-1])
                    )
                    .as_quat()
                    .astype("<f4")
                )
            p = OUT / "native" / (k + ".npz")
            np.savez(p, **out)
            q.update(out)
        result = record(ctx, q)
        data[k] = {"original": initial, "candidate": result}
        if k != dash.DASH:
            data[k]["sha"] = sha256(p.read_bytes()).hexdigest()
        print(
            k,
            len(t),
            *[round(result[s]["shaft_error_mm"], 5) for s in ("Left", "Right")],
        )
    (OUT / "native.json").write_text(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
