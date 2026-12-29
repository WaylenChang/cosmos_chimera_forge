"""Keep the 559 control independent from the later 638 replacement."""

import numpy as np
from motion635_audit import (
    OUT,
    h,
    check,
    rows,
    verify,
    measure,
    output,
    sha256,
    angle,
)


def run():
    raw, d, a = h.read(h.SRC / "amemori_sumiha.glb")
    check(sha256(raw).hexdigest() == h.MODEL, "Bind")
    _, inv, _ = h.rig(d, a)
    bind = {k: np.linalg.inv(v) for k, v in inv.items()}
    (original,) = [
        r for r in rows(OUT / "input.csv") if r["clip"] == "chr_field_deploy"
    ]
    replacement = dict(
        original, study="638", image="../motion638/views/chr_field_deploy.jpg"
    )
    runs = {}
    wrists = []
    for row in (original, replacement):
        capture, digits, record = verify(row, {})
        tag = row["study"]
        for side in h.SIDES:
            meta, samples = measure(
                side, capture["frames"], record, inv, bind, {}, {}, {}
            )
            meta.update(
                digit_fold_steps=digits["summary"][side],
                source=record["receipt_sha256"],
            )
            wrists.append(meta)
            runs[tag, side] = samples
    out = []
    for side in h.SIDES:
        prev, new = [runs[t, side] for t in ["559", "638"]]
        check(len(prev) == len(new) == 48, "Duration")
        for left, right in zip(prev, new):
            result = {"side": side, "frame": left["frame"]}
            for name in ("forearm", "palm", "thumb_side"):
                x, y = [np.fromstring(r[name], sep=" ") for r in (left, right)]
                result[name + "_delta_deg"] = round(
                    float(angle(x / np.linalg.norm(x), y / np.linalg.norm(y))), 6
                )
            for name in ("spin_deg", "roll_deg", "bend_deg", "flex_deg", "radial_deg"):
                result["559_" + name] = left[name]
                result["638_" + name] = right[name]
            result["max_projected_digit_delta_deg"] = max(
                abs(left[k] - right[k])
                for k in left
                if k.startswith(h.DIGITS) and not k.endswith("_step_deg")
            )
            out.append(result)
    output("field_compare.csv", out)
    output("field_wrists.csv", wrists)
    for m in wrists:
        print(
            m["study"],
            m["side"],
            m["spin_deg"],
            m["roll_deg"],
            m["bend_deg"],
            m["step_deg"],
        )
    for k in ("forearm_delta_deg", "palm_delta_deg", "max_projected_digit_delta_deg"):
        print(k, max(r[k] for r in out))


if __name__ == "__main__":
    run()
