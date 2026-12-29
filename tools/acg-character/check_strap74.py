"""Compare matched 63c and strap74 captures, including new contact keys."""

import json
import sys
from hashlib import sha256
from statistics import mean

from fit_release import BASE, DEST, ROLES, verify

room = BASE / "strap74"


def read(name):
    folder = room / name
    receipt = json.loads((folder / "served.json").read_bytes())
    for key in ["studio.js", *(r + "-astra_fit.glb" for r in ROLES)]:
        path = (DEST if name == "control" else room) / key.replace("-astra_fit", "")
        if name in ("review", "testB") and key == "studio.js":
            path = folder / key
        if sha256(path.read_bytes()).hexdigest() != receipt[key]:
            raise ValueError(path)
        if (
            key.endswith(".glb")
            and path.read_bytes() != (DEST / path.name).read_bytes()
        ):
            raise ValueError(key)
    records = {}
    for line in (folder / "rows.jsonl").read_bytes().splitlines():
        row = json.loads(line)
        key = row["role"], row["style"], row["clip"]
        if name != "control" and row["remount"] > 1e-6:
            raise ValueError(f"Strap drift after remount: {key}")
        if key in records or len(row["fit"]) != 4:
            raise ValueError(key)
        records[key] = row
    return records


def gaps(role, side):
    # Exclude stitched returns on the pack. Pair the two Amemori sheets.
    if role == "amemori_sumiha":
        flat = sum(side, [])
        return [
            flat[j * 7 : j * 7 + 7] + flat[427 + j * 7 : 434 + j * 7]
            for j in range(4, 41)
        ]
    return side[3:33] if role == "roen" else side[2:17]


def stats(role, records):
    hits = {}
    near = []
    edges = []
    for key, row in records.items():
        if key[0] != role:
            continue
        for t, f in enumerate(row["fit"]):
            for pair, (count, _) in f["results"].items():
                hits["/".join([*key, str(t), pair])] = count
            for side in f["cloth"]:
                for r in gaps(role, side):
                    near.append(min(r))
                    # Minimum unsigned surface distance on each side of the width.
                    if role == "roen":
                        a, b = r[1:6], r[7:12]
                    elif role == "yeh_chengxi":
                        a, b = r[8:13], r[:3] + r[18:]
                    else:
                        a, b = [r[0], r[7]], [r[6], r[13]]
                    edges.extend((min(a), min(b)))
    print(
        role,
        len(near),
        sum(hits.values()),
        "section/edge mean, edge p95 mm",
        *(
            round(x, 2)
            for x in [mean(near), mean(edges), sorted(edges)[int(len(edges) * 0.95)]]
        ),
    )
    return hits


if __name__ == "__main__":
    verify()
    study = sys.argv[1] if len(sys.argv) > 1 else "final74"
    a, b = read("control"), read(study)
    expected = {
        (r, s, c)
        for r in ROLES
        for s in ("original", "alternate")
        for c in ("chr_idle", "chr_walk", "chr_run")
    }
    if a.keys() != expected or b.keys() != expected:
        raise ValueError(expected ^ b.keys())
    print("Peak remount change mm", 1000 * max(r["remount"] for r in b.values()))
    report = {}
    totals = [0, 0]
    for role in ROLES:
        old = stats(role, a)
        new = stats(role, b)
        totals[0] += sum(old.values())
        totals[1] += sum(new.values())
        report[role] = {
            k: [old.get(k, 0), new.get(k, 0)] for k in sorted(old.keys() | new.keys())
        }
        print(
            "new/cleared/worse",
            len(new.keys() - old.keys()),
            len(old.keys() - new.keys()),
            sum(new[k] > old[k] for k in new.keys() & old.keys()),
        )
    print("All pairs", totals)
    (room / study / "comparison.json").write_text(
        json.dumps(report, indent=2), encoding="utf8"
    )
