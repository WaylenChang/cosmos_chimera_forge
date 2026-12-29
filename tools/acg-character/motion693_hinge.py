"""Independent full arm contact test on the climbing fixture, including all interpolated channels."""

import numpy as np
import json
from hashlib import sha256
from scipy.spatial.transform import Slerp, Rotation as R
from motion675_skin import ART, require
import motion675_skin as skin

OUT = ART / "motion693"
K = "chr_ledge_climb_up"


def main():
    skin.setup()
    p = ART / f"motion671/hinge/{K}.npz"
    x = dict(np.load(p))
    grid = x.pop("time")

    def inject(q, t):
        for b, v in x.items():
            if b == "hip":
                q["Hips", "translation"] = np.stack(
                    [np.interp(t, grid, y) for y in v.T], axis=1
                )
            else:
                q[b, "rotation"] = Slerp(grid, R.from_quat(v))(
                    np.clip(t, *grid[[0, -1]])
                ).as_quat()

    report = skin.solve(K, 120, inject)
    report.update(source=sha256(p.read_bytes()).hexdigest())
    OUT.mkdir(exist_ok=True)
    (OUT / f"{K}.json").write_text(json.dumps(report, indent=2))
    print(len(report["hits"]), list(report["hits"].items())[:5])
    require(not report["hits"], "arm clearance")


if __name__ == "__main__":
    main()
