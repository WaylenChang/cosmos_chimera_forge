import csv
import json
from hashlib import sha256
from motion758_pack import BASE, GLB, read, skeleton, channels, require
import numpy as np


def review():
    old = BASE / "motion765"
    current = BASE / "motion773"
    views = BASE / "motion772"
    trial = json.loads((views / "trial.json").read_bytes())
    ordered = {t["clip"]: t for t in trial}
    before, lib, a = read(old / GLB)
    after, data, b = read(current / GLB)
    require(skeleton(lib)[0] == skeleton(data)[0], "bind")
    for binary, p in [(before, old), (after, current)]:
        require(
            sha256(binary).hexdigest()
            == json.loads((p / "manifest.json").read_bytes())["sha256"],
            "hash",
        )
    exact = []
    for x, y in zip(lib["animations"], data["animations"], strict=True):
        k = x["name"]
        require(y["name"] == k, k)
        ca, cb = channels(x, skeleton(lib)[1]), channels(y, skeleton(data)[1])
        require(set(ca) == set(cb), k)
        same = all(
            np.array_equal(a(t[c]), b(cb[key][c]))
            for key, t in ca.items()
            for c in ["input", "output"]
        )
        require(same == (k not in ordered), k + " scope")
        if same:
            exact.append(k)
    assert len(exact) == 214
    hands = list(
        csv.DictReader((BASE / "motion768/visual.csv").open(encoding="utf-8-sig"))
    )
    assert len(hands) == 94 and all(row["clip"] in exact for row in hands)
    transitions = json.loads((BASE / "motion774/switches.json").read_bytes())
    assert not transitions["problems"] and len(transitions["records"]) == 129
    disposed = sum(len(r["removed"]) for r in transitions["records"])
    assert all(
        not m["parent"] and m["geometry"] == 1 and m["material"] == 1
        for r in transitions["records"]
        for m in r["removed"]
    )
    assets = json.loads((current / "weapon-meshes.json").read_bytes())
    tracks = json.loads((current / "weapon-tracks.json").read_bytes())
    require(
        len(tracks) == 46
        and len(assets) == 25
        and set(assets) == {name for t in tracks.values() for name in t["mesh_keys"]},
        "mesh",
    )
    (current / "delta.json").write_text(
        json.dumps(
            dict(
                parent=sha256(before).hexdigest(),
                unchanged=exact,
                replaced=list(ordered),
                hand_reviews_carried=len(hands),
                disposed=disposed,
            ),
            indent=2,
        )
    )
    rows = list(csv.DictReader((old / "actions.csv").open(encoding="utf-8-sig")))
    url = rows[0]["player"].split("&gait=")[0].replace("19576", "19584")
    for row in rows:
        row["player"] = url + "&gait=" + row["clip"][4:]
    for t, title in zip(trial, ["拔刀", "收刀", "蹲姿格擋", "單手劍下斬"], strict=True):
        k = t["clip"]
        n = len(json.loads((views / f"views/{k}.json").read_bytes())["cols"])
        rows.append(
            dict(
                clip=k,
                family=title,
                design=t["design"],
                view=772,
                sampled_frames=n,
                event_frame=tracks[k]["event_frame_30"],
                player=url + "&gait=" + k[4:],
                capture=f"../motion772/views/{k}.jpg",
                source_npz_sha256=t["source"],
            )
        )
    assert {r["clip"] for r in rows} == set(tracks) and all(
        (current / r["capture"]).exists() for r in rows
    )
    with (current / "actions.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    text = (old / "README.md").read_text(encoding="utf8")
    for prev, new in [
        ("19576", "19584"),
        ("764", "772"),
        ("motion766", "motion774"),
        ("37 replacements", "41 replacements"),
        ("42 revised", "46 revised"),
        ("20 unique", "25 unique"),
        ("271 removed", f"{disposed} removed"),
    ]:
        text = text.replace(prev, new)
    text = text.replace(
        "## Final checks",
        """## Four paired updates

Read [coverage](../motion775/coverage.csv) separately from import parity. 55 of 124 equipped actions have at least one same-side shoulder, elbow and wrist observation. 45 have incomplete measurements and 24 use an analogous action. Bone parity does not certify the source or each equipment branch. The [94 unarmed visual checks](../motion768/visual.csv) carry forward through [exact sampler comparisons](delta.json). Original take and license records for 57 earlier unarmed motions remain unresolved.

- [Draw and seat](../motion769/README.md) use two actor-space streams, pose and sheath. Mesh order is dagger, sheath. Draw FX is frame 6. Sheathing has no event. Frame 11 is a seating landmark. Check [local offsets](../motion772/seat.json).
- [Crouch guard](../motion770/README.md) and [front cut](../motion771/README.md) use a right sword and left shield, in that order. The cut hits at frame 10. Its blade sample moved 58.66 mm and draw FX moved 7.16 mm relative to the prior local samples. The [game data](../motion776/contracts.json) does not define these coordinates. Other equipment combinations remain unverified.

## Final checks""",
    )
    (current / "README.md").write_text(text, encoding="utf8")
    print(len(exact), len(rows), len(assets), disposed)


if __name__ == "__main__":
    review()
