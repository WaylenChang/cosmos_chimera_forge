"""Match the 126 control at identical history, clip time and wardrobe."""

import json
import sys
import audit115 as audit
import resume_silk114 as motion

room = audit.room
base = room.parent / "rain82silk126"
quick = "--quick" in sys.argv


def read(path):
    return json.loads(path.read_bytes())


def load(path):
    motion.receipts(path, path.parent)
    if read(path / "mount.json") != read(base / "check/mount.json"):
        raise ValueError("Outfit drift")
    return read(path / "result.json")["results"]


if "--between" in sys.argv:
    before = room / "between126"
    motion.receipts(before, base)
    old = read(before / "result.json")["results"]
    new = load(room / "between")
    if len(old) != 12 or len(new) != 12:
        raise ValueError("Expected four intermediate poses per gesture")
    audit.clips = [
        x
        for x in audit.clips
        if x in ("chr_mine_pick", "chr_revive_ally", "chr_interact_pickup")
    ]
    audit.room = room / "between"
    audit.contacts(old, new)
    sys.exit()

if quick:
    old = (
        [
            x
            for x in load(base / "checkhit")
            if x["name"] in ("chr_mine_pick", "chr_revive_ally", "chr_interact_pickup")
        ]
        if room.name != "rain82silk127"
        else load(base / "checkhit")[:12]
    )
    new = load(room / "quick")
    for a, b in zip(old, new, strict=True):
        assert (a["name"], a["t"]) == (b["name"], b["t"])
        for label, selector in [
            ("self", lambda k: "|" not in k),
            ("pleat", lambda k: "Knife pleat" in k),
            (
                "opposite",
                lambda k: k.count("Draped silk") == 2 and not k.startswith("separate:"),
            ),
        ]:
            totals = [
                sum(n for k, n in item["hits"].items() if selector(k))
                for item in [a, b]
            ]
            print(a["name"], round(a["t"], 3), label, *totals)
    sys.exit()
old, new = load(base / "check"), load(room / "check")
audit.save("softness.json", motion.compare(old, new))


audit.compare(old, new)
if (room / "checkhit/result.json").exists():
    audit.contacts(load(base / "checkhit"), load(room / "checkhit"))
