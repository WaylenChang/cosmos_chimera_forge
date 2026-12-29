"""Native deep-flexion entry from each unmodified room, including pressure retries."""

import base64
from collections import Counter
import io
import json
from time import monotonic

from PIL import Image
import numpy as np

from control352 import draw_probe
from measure328 import read, run
from stage412 import ROOM, check, release


def capture(code, probe, out):
    # Keep all physical steps, including the four entry steps with pressure.
    new = probe.replace("['climb_move',12],['run',6],['walk',3]", "['pet_s',8]")
    new = draw_probe(new)
    new = new.replace("if([0,3,n,30,33,60,63].includes(j)){", "{")
    new = new.replace(
        "canvas.width=320;canvas.height=320;",
        "canvas.width=renderer.domElement.width;canvas.height=renderer.domElement.height;",
    )
    new = new.replace("drawImage(renderer.domElement,0,0,320,320)", "drawImage(renderer.domElement,0,0)")
    new = new.replace("const snapshots=[]", "const fits=[],snapshots=[]")
    new = new.replace(
        "function capture(v,j){", "function capture(v,j){fits.push({...window.fitStats412});"
    )
    new = new.replace("return {draw,raw,summary:", "return {fits,draw,raw,summary:")
    release.require(
        "return {fits,draw,raw,summary:" in new
        and "['pet_s',8]" in new
        and "renderer.clear();" in new
        and code.count(json.dumps(probe)) == 1,
        "Missing capture hook",
    )
    return code.replace(json.dumps(probe), json.dumps(new))


def pixels(url):
    data = base64.b64decode(url.split(",")[1])
    return np.array(Image.open(io.BytesIO(data)).convert("RGBA"), dtype=np.int16)


def order_delta(x, y):
    # Resolve per-room traversal indices before comparing identical draws.
    # This is diagnostic only. Ordered submission and image gates remain strict.
    def calls(frame):
        for index, *attributes in frame["order"]:
            mesh = frame["meshes"][index] if type(index) is int else index
            yield json.dumps([mesh, *attributes])

    a, b = list(calls(x)), list(calls(y))
    return {
        "draws": [len(a), len(b)],
        "sameMultiset": Counter(a) == Counter(b),
        "differentOrder": sum(v != w for v, w in zip(a, b)) + abs(len(a) - len(b)),
    }


def main():
    check()
    release.verify(live=True)
    start = monotonic()
    # Both are real mounted players. The probe changes only the clock and observations.
    folders = [run(c, True, ROOM, False, capture) for c in (False, True)]
    a, b = [read(folder, "result") for folder in folders]
    release.require(read(folders[0], "mount") == read(folders[1], "mount"), "Outfit changed")
    release.require(
        all(len(obj[k]) == 9 for obj in (a, b) for k in ("draw", "snapshots", "images", "fits")),
        "Incomplete draw history",
    )
    report = dict(
        receipts=[f.name for f in folders],
        elapsed=monotonic() - start,
        identical={k: a[k] == b[k] for k in ("snapshots", "draw", "raw")},
        frames=[],
    )
    for j, (x, y) in enumerate(zip(a["images"], b["images"], strict=True)):
        left, right = pixels(x), pixels(y)
        release.require(left.shape == right.shape == (650, 560, 4), "Native dimensions changed")
        delta = right - left
        yy, xx = np.nonzero(np.any(delta, axis=2))
        diffs = np.column_stack((xx, yy, delta[yy, xx])).tolist()
        report["frames"].append(
            dict(step=j, changes=diffs, order=order_delta(a["draw"][j], b["draw"][j]))
        )
    report["fit"] = b["fits"][-1]
    (folders[1] / "deep.json").write_text(json.dumps(report), encoding="utf8")
    print(
        report["receipts"],
        report["elapsed"],
        report["identical"],
        report["fit"],
        "Pixel changes",
        [len(r["changes"]) for r in report["frames"]],
    )
    release.require(
        report["fit"]["retry412"] > b["fits"][0]["retry412"]
        and report["fit"]["accepted412"] > b["fits"][0]["accepted412"],
        "Unexercised branch",
    )
    release.require(
        all(report["identical"].values()) and not any(r["changes"] for r in report["frames"]),
        "Deep-flexion image or state mismatch",
    )
    return report


if __name__ == "__main__":
    main()
