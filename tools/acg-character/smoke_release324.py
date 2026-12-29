"""Replay three mounted idle ticks in the existing CDP session and compare 324F."""
import json
from time import time_ns

from amemori324 import BASE, DEST, PORT, MANIFEST, verify, require
from survey324 import capture, probe, base


def smoke():
    verify(live=True)
    p = capture.probe
    p.groups["standing"] = {"idle": [1]}
    schedule = p.schedule
    original = p.source.probe

    def plan(names):
        entries = schedule(names)
        require(entries[0][1] == "chr_idle", "Idle unavailable")
        entries[0][3] = 3
        return entries

    def instrument():
        return base.change(probe(), "for(const t of times){",
                           "if(c.name==='chr_idle')times.length=3;for(const t of times){")

    suffix = "release_" + str(time_ns())
    try:
        p.source.probe = instrument
        p.schedule = plan
        p.run(DEST, PORT, suffix, ["idle"])
    finally:
        p.schedule = schedule
        p.source.probe = original
        del p.groups["standing"]
    folder = BASE / ("focus" + DEST.name[-3:] + "_" + suffix)
    control = BASE / "focus324_Fchecks"
    require(json.loads((folder / "served.json").read_bytes())["studio.js"] ==
            MANIFEST["generated"]["studio.js"], "Wrong player")
    require((folder / "mount.json").read_bytes() == (control / "mount.json").read_bytes(), "Outfit drift")
    clip, = json.loads((folder / "result.json").read_bytes())
    reference = json.loads((control / "result.json").read_bytes())[0]
    require(clip["id"] == reference["id"] and clip["advanced"] == 3, "Idle mismatch")
    for a, b in zip(reference["rows"], clip["rows"], strict=True):
        for key in ("step", "t", "pieces", "thighs", "extension", "waist", "extra"):
            require(a[key] == b[key], (key, b["step"]))
    print("Idle parity verified", folder)


if __name__ == "__main__":
    smoke()
