"""Capture event close-ups in a background test tab, outside long dress batches."""

import json
import sys
import motion429_preview as capture
import motion445_stage as stage
from motion446_tab import isolated
from measure328 import run
from motion446_window import in_window
from motion429_rig import require


def focused(js):
    return stage.bare(js).replace(
        "0,Math.round(n*.25),EVENT429??Math.round(n*.5),Math.round(n*.75),n-1",
        "...FOCUS445",
    )


def test(keys):
    root = stage.OUT / "focus"
    root.mkdir(exist_ok=True)
    with (stage.OUT.parent / "motion442/wrist432.csv").open() as stream:
        import csv

        records = list(csv.DictReader(stream))

    def session(candidate, parity, folder, strip, edit):
        def bg(code, old, dirname):
            return in_window(isolated(edit(code, old, dirname).encode()).decode())

        return run(candidate, parity, folder, strip, bg)

    capture.run = session
    rows = [
        r
        for r in json.loads((stage.OUT / "trial.json").read_bytes())
        if r["clip"] in keys
    ]
    require(len(rows) == len(keys), "focus names")
    trial = root / "trial.json"
    encoded = json.dumps(rows)
    require(not trial.exists() or trial.read_text() == encoded, "focus scope")
    trial.write_text(encoded)
    for key in keys:
        if (root / "views" / (key + ".json")).exists():
            continue
        side = [r for r in records if r["clip"] == key]
        f = int(max(side, key=lambda r: float(r["live_step"]))["live_step_at"])
        b = int(max(side, key=lambda r: float(r["live_bend"]))["live_bend_at"])
        n = int(side[0]["n"])
        ids = sorted(
            {
                0,
                n - 1,
                *[
                    i
                    for pivot in [f, b]
                    for i in range(pivot - 1, pivot + 2)
                    if 0 <= i < n
                ],
            }
        )

        def events(js):
            return focused(js).replace("FOCUS445", json.dumps(ids))

        capture.capture(
            key, root=root, stage=stage.STAGE, manifest=stage.META, transform=events
        )
        require(
            json.loads((root / "views" / (key + ".json")).read_bytes())["bare"], "bare"
        )


if __name__ == "__main__":
    test(["chr_" + s for s in sys.argv[1:]])
