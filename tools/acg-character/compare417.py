"""Compare the two room captures by clip and tick. Positions use millimetres."""

import csv
import json
import math
import sys
from collections import Counter

from stage417 import ARCHIVE, ROOM, URL, catalog, release, PIN

ENTRY = URL + release.ENTRY
CONTROL = "match1798209095006829900"
ROLL = {
    "roll_dodge": 2,
    "crouch_roll": 2,
    "roll_dodge_left": 0,
    "roll_dodge_right": 0,
    "roll_dodge_backward": 2,
}
PROXIES = {
    "GreataxeHammer",
    "Longbow",
    "HeavyCrossbow",
    "HarpoonGun",
    "Blowgun",
    "Sickle",
    "Sling",
}
EXTRAS = dict(
    jump_forward="向前跳",
    jump_backward="向後跳",
    jump_left="向左跳",
    jump_right="向右跳",
    roll_dodge_left="左滾",
    roll_dodge_right="右滾",
    roll_dodge_backward="後滾",
    sleeve_cycle="袖擺測試",
)


def load(path, file):
    return json.loads((path / (file + ".json")).read_bytes())


def check(folder, partial=False, control=CONTROL):
    before = ARCHIVE / control
    source = load(before, "served")
    current = load(folder, "served")
    assert source["studio.js"] == PIN and current["studio.js"] == release.digest(
        (folder if (folder / "studio.js").is_file() else ROOM) / "studio.js"
    )
    assert (
        source["amemori_sumiha-astra_fit.glb"]
        == current["amemori_sumiha-astra_fit.glb"]
    )
    assert load(before, "mount") == load(folder, "mount")
    raw, trial = (load(d, "trace") for d in (before, folder))
    spec = catalog()
    expected = set(spec) | {"chr_" + k for k in EXTRAS}
    assert raw["summary"]["joints"] == trial["summary"]["joints"]
    assert set(raw["clips"]) == expected and set(trial["clips"]) <= expected
    if not partial:
        assert trial["summary"] == raw["summary"]
        assert list(trial["clips"]) == list(raw["clips"])
        assert len(list(folder.glob("sheet*.jpg"))) == 6
    rows = []
    counts = Counter()
    flags = []
    for key, b in trial["clips"].items():
        a = raw["clips"][key]
        name = key[4:]
        assert len(b["rows"]) == len(a["rows"]) == b["n"] == a["n"]
        assert b["ev"] == a["ev"]
        assert all(
            len(r) == 17
            and all(len(x) == 3 and all(math.isfinite(z) for z in x) for x in r)
            for r in b["rows"]
        )
        delta = [i for i, (r, s) in enumerate(zip(a["rows"], b["rows"])) if r != s]
        locks = [0, 1, 2, 3, 6, 7, 8, 9, 10, 13, 14, 15, 16]
        if name in ROLL:
            forward = ROLL[name]
            end = b["rows"][-1][0]
            old = a["rows"][-1][0]
            assert (
                abs(end[2 - forward]) <= 5
                and abs(math.hypot(*end[::2]) - math.hypot(*old[::2])) <= 3
            )
            assert (end[forward] < 0) == (name.endswith(("right", "backward")))
            assert all(x[0][1] == y[0][1] for x, y in zip(a["rows"], b["rows"]))
            counts["direction"] += 1
        else:
            assert all(
                x[i] == y[i] for x, y in zip(a["rows"], b["rows"]) for i in locks
            ), key
        gear = b["gear"]
        if gear:
            assert not b.get("prop") and len(b["props"]) == b["n"]
            assert all(
                len(objects) == len(gear) and all(o[0] > 0 for o in objects)
                for objects in b["props"]
            )
        proxy = bool(PROXIES.intersection(gear))
        if key in spec:
            n, loop, events, desc = spec[key]
            assert b["n"] in (n, n - 1) and all(
                0 <= e["frame"] < b["n"] for e in events
            )
        else:
            n, events, desc = "", [], EXTRAS[name]
        error = b.get("error", 0) * 1000
        peak = max(
            (math.dist(r[i], s[i]), j, i)
            for j, (r, s) in enumerate(zip(b["rows"], b["rows"][1:]))
            for i in [5, 12]
        )
        prev = max(
            math.dist(r[i], s[i])
            for r, s in zip(a["rows"], a["rows"][1:])
            for i in [5, 12]
        )
        if error > 0.5 or peak[0] > max(145, prev + 25):
            flags.append((name, round(error, 2), round(peak[0]), peak[1], round(prev)))
        for k, add in dict(
            clips=1,
            ticks=b["n"],
            links=len(gear),
            gear=bool(gear),
            shared=bool(b.get("prop")),
            proxy=proxy,
            changed=bool(delta),
            samples=len(delta),
            digits="unarmed_fist" in name,
        ).items():
            counts[k] += add
        counts["worstGripMm"] = max(counts["worstGripMm"], error)
        labels = gear or ([b["prop"]] if b.get("prop") else [])
        if name == "cook_camp":
            labels = labels + ["CookingPot"]
        if name == "backpack_open":
            labels = ["Pack"]
        kind = (
            "示意"
            if proxy
            else "試裝模型"
            if gear
            else "共用道具"
            if b.get("prop")
            else "穿戴"
            if labels
            else ""
        )
        rows.append(
            [
                key,
                desc,
                n,
                b["n"],
                " ".join(f"{e['name']}@{e['frame']}" for e in events),
                a.get("prop", ""),
                " + ".join(labels),
                kind,
                len(delta),
                round(error, 3) if gear else "",
                round(peak[0], 1),
                b["ev"],
                "" if name == "sleeve_cycle" else ENTRY + "&gait=" + name,
            ]
        )
    with (folder / "actions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "動作",
                "用途",
                "規格幀數",
                "播放步數",
                "事件",
                "416 自動",
                "417 自動",
                "來源",
                "關節位置變化步數",
                "新握點最大誤差 mm",
                "單步手腕最大位移 mm",
                "截圖步",
                "試裝連結",
            ]
        )
        writer.writerows(rows)
    result = dict(summary=counts, review=flags, player=current, control=control)
    (folder / "comparison.json").write_text(json.dumps(result, indent=2))
    print(counts, flags, ENTRY)


if __name__ == "__main__":
    check(ROOM / sys.argv[1], "--partial" in sys.argv)
