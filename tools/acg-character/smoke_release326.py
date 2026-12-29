"""Check the selected 326 default mount against the recorded Paint 326 idle."""
import json
import os
import subprocess
import time

import amemori_release326 as release
from cloth326 import program, source


def smoke():
    release.verify(live=True)
    control = source / "all326v1"
    catalog = json.loads((control / "catalog.json").read_bytes())
    idle, = [i for i, row in enumerate(catalog) if row[1] == "chr_idle"]
    runner = program(release.PORT, [idle])
    marker = "for(const t of times){"
    release.require(runner.count(marker) == 1, "Unexpected replay loop")
    runner = runner.replace(marker, "times.length=3;"+marker)
    out = release.DEST / ("smoke" + str(time.time_ns()))
    print(out, flush=True)
    env = dict(os.environ, OUT=out.name, ROOM_CDP_PORT="19383", BASE155="0", CONTINUOUS="1")
    env.pop("DENSE", None)
    subprocess.run(["node", "-", "detail"], cwd=release.DEST, input=runner,
                   encoding="utf8", env=env, check=True)
    for name in ("mount.json", "catalog.json"):
        release.require((out/name).read_bytes() == (control/name).read_bytes(), name)
    with (control/"clips.jsonl").open("rb") as f:
        ref, = json.loads(next(line for i, line in enumerate(f) if i == idle))
    clip, = json.loads((out/"result.json").read_bytes())
    release.require(clip["id"] == ref["id"] and len(clip["rows"]) == 3, "Wrong idle")
    for a,b in zip(ref["rows"][:3], clip["rows"], strict=True):
        for key in ("t","hits","pieces","thighs","extension","waist","strain","walls"):
            release.require(a[key] == b[key], (a["t"],key))
    print("Paint 326 idle parity verified", flush=True)


if __name__ == "__main__":
    smoke()
