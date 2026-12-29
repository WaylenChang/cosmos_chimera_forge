"""Independent full arm contact test on the braced standard, including all interpolated channels."""

import numpy as np
import json
from hashlib import sha256
from scipy.spatial.transform import Slerp, Rotation as R
from motion675_skin import ART, require
import motion675_skin as skin

OUT = ART / "motion695/standoff"
K = "chr_sup_war_banner_plant"


def main():
    skin.setup()
    p = ART / f"motion695/standoff/body/{K}_141.npz"
    x = dict(np.load(p))
    grid = x.pop("time")

    def inject(q, t):
        for b, v in x.items():
            if b != "hip" and (b, "rotation") not in q:
                continue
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
