"""Remove redundant room transport payloads once the full local capture is verified."""

import base64
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import time

BASE = Path(__file__).resolve().parents[2] / "Art/_incoming"
ROOMS = BASE / "astraArt18/fitting"
OUT = BASE / "motion528"
# Finished, sequential room studies. Exclude independent sweeps and rejected trials.
FINISHED = (
    438,
    441,
    445,
    446,
    450,
    452,
    457,
    458,
    466,
    468,
    469,
    470,
    475,
    476,
    484,
    496,
    499,
    501,
    508,
    510,
    516,
    518,
    522,
    529,
    530,
    532,
    541,
    542,
    546,
    547,
    548,
    557,
    559,
    560,
    566,
    567,
    572,
    577,
    579,
    580,
    582,
)


def regular(path):
    return path.is_file() and path.resolve() == path and path.stat().st_nlink == 1


def receipt(study, view, pins, minimum_age):
    if not regular(view) or not regular(view.with_suffix(".jpg")):
        return
    data = json.loads(view.read_bytes())
    folder = data.pop("folder", None)
    if not folder or not re.fullmatch("match[0-9]{15,23}", folder):
        return
    room = ROOMS / study / folder
    src = room / "result.json"
    if not regular(src) or time.time() - src.stat().st_mtime < minimum_age:
        return
    if any((room / k).exists() for k in ("error.json", "failure.json", "failed.json")):
        return
    if not all(regular(room / k) for k in ("served.json", "mount.json")):
        return
    served = json.loads((room / "served.json").read_bytes())
    if set(served) != {"studio.js", "amemori_sumiha-astra_fit.glb"} or any(
        pins.get(k.replace("-astra_fit", "")) != v for k, v in served.items()
    ):
        return
    if json.loads((room / "mount.json").read_bytes()).get("role") != "amemori_sumiha":
        return
    if (
        data.get("clip") != view.stem
        or data.get("entry") != view.stem
        or not data.get("cols")
        or len(data["frames"]) != data["n"]
    ):
        return
    raw = src.read_bytes()
    source = json.loads(raw)
    uri = source.pop("jpeg", "")
    if not uri.startswith("data:image/jpeg;base64,") or source != data:
        return
    jpg = view.with_suffix(".jpg")
    if base64.b64decode(uri.partition(",")[2], validate=True) != jpg.read_bytes():
        return
    return dict(
        path=str(src.relative_to(BASE)),
        view=str(view.relative_to(BASE)),
        bytes=len(raw),
        sha256=sha256(raw).hexdigest(),
        archive=sha256(view.read_bytes()).hexdigest(),
        jpg=sha256(jpg.read_bytes()).hexdigest(),
    )


EXTRA = {
    532: (533, 536),
    541: (544,),
    542: (545,),
    547: (552,),
    548: (554, 555),
    560: (563,),
    582: (575,),
}


def clean(tags, apply=False, minimum_age=120):
    dest = OUT / ("transport" + str(time.time_ns()) + ".jsonl")
    OUT.mkdir(exist_ok=True)
    total = count = 0
    with dest.open("x", encoding="utf-8") as out:
        for tag in tags:
            study = "motion" + str(tag)
            manifest = ROOMS / study / (str(tag) + ".json")
            if not manifest.is_file():
                continue
            pins = json.loads(manifest.read_bytes())["inputs"]
            paths = [
                BASE / ("motion" + str(s)) / "views" for s in (tag, *EXTRA.get(tag, ()))
            ]
            if tag in (577, 580):
                paths.extend(
                    BASE / study / x / "views" for x in ("alternate", "original")
                )
            for view in sorted(v for p in paths for v in p.glob("chr_*.json")):
                proof = receipt(study, view, pins, minimum_age)
                if not proof:
                    continue
                if apply:
                    src = BASE / proof["path"]
                    if (
                        src.parent.parent != ROOMS / study
                        or not regular(src)
                        or sha256(src.read_bytes()).hexdigest() != proof["sha256"]
                    ):
                        raise RuntimeError(src)
                    out.write(json.dumps(dict(verified=proof)) + "\n")
                    out.flush()
                    src.unlink()
                out.write(
                    json.dumps(
                        dict(action="removed" if apply else "candidate", **proof)
                    )
                    + "\n"
                )
                out.flush()
                total += proof["bytes"]
                count += 1
    print(dest, count, total)


if __name__ == "__main__":
    clean(FINISHED, sys.argv[1:] == ["--apply"])
