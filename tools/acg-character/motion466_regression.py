"""Validate exclusive mounting and verify past poses in a cumulative sibling."""

import json
import numpy as np
from motion429_preview import capture
from motion429_rig import require
import motion457_stage as shield
import motion458_stage as fishing
import motion466_stage as study


def main():
    root = study.OUT / "regression"
    root.mkdir(exist_ok=True)
    jobs = {shield.NAME: shield, "chr_fish_cast": fishing, "chr_fish_reel": fishing}
    (root / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in jobs])
    )
    scores = {}
    for k, old in jobs.items():
        path = root / "views" / (k + ".json")
        if not path.is_file():
            capture(
                k,
                root=root,
                stage=study.STAGE,
                manifest=study.META,
                transform=old.detail,
            )
        ref = json.loads((old.OUT / "views" / path.name).read_bytes())["frames"]
        frames = json.loads(path.read_bytes())["frames"]
        require(len(frames) == len(ref), "density")
        peak = 0.0
        for x, y in zip(frames, ref, strict=True):
            require(x["visible"] == y["visible"], "visible")
            if old == shield:
                require(np.allclose(x["shield"], y["shield"], atol=1e-6), "shield")
            else:
                require(
                    np.allclose(x["line"], y["line"], atol=1e-6)
                    and all(
                        np.allclose(x["gear"][n], y["gear"][n], atol=1e-6)
                        for n in y["gear"]
                    ),
                    "rod pose",
                )
            peak = max(
                peak,
                max(
                    np.max(abs(np.asarray(x["joints"][n]) - v))
                    for n, v in y["joints"].items()
                ),
            )
        scores[k] = dict(n=len(frames), peak=float(peak))
        print(k, scores[k])
    (root / "parity.json").write_text(json.dumps(scores, indent=2))
    require(all(s["peak"] < 1e-6 for s in scores.values()), "motion parity")


if __name__ == "__main__":
    main()
