"""Report every sampled contact and worst material errors in short replays."""

import json
import statistics
import sys
from cloth164 import room as control, digest


def audit(folder, expected_names=None):
    source = json.loads((folder / "served.json").read_bytes())
    if (
        digest(folder.parent / "studio.js") != source["studio.js"]
        or digest(folder.parent / "amemori_sumiha.glb")
        != source["amemori_sumiha-astra_fit.glb"]
    ):
        raise ValueError("Player or mesh changed")
    data = json.loads((folder / "result.json").read_bytes())
    if expected_names is not None:
        if [c["name"] for c in data] != list(expected_names) or len(set(expected_names)) != len(data) or not data:
            raise ValueError("Unexpected audit selection")
    if len({c["id"] for c in data}) != (3 if expected_names is None else len(expected_names)):
        raise ValueError("Incomplete audit")
    report = {}
    for clip in data:
        rows = clip["rows"]
        if rows[0]["t"] != 0 or abs(rows[-1]["t"] - clip["duration"]) > 1e-7:
            raise ValueError("Endpoints")
        contacts = {}
        peaks = {}

        def record(k, x):
            if k not in peaks or peaks[k][0] < x:
                peaks[k] = (round(x, 6), round(row["t"], 4))

        for i, row in enumerate(rows):
            if i and not 0 < row["t"] - rows[i - 1]["t"] <= 1 / 30 + 1e-7:
                raise ValueError("Skipped step")
            if len(row["hits"]) != 4 or len(row["panels"]) != 4:
                raise ValueError("Missing sleeve")
            for f, h in enumerate(row["hits"]):
                if h:
                    contacts.setdefault(i, {})[f] = len(h)
            for s in row["strain"]:
                record("width", max(abs(s[0]), abs(s[1])))
                record("areaPct", abs(s[2]))
                record("reversals", s[3])
            for panel in row["panels"]:
                record("length", panel[1])
                record("thickness", panel[4])
            if len(row["bottoms"]) != 7:
                raise ValueError("Missing bottom panels")
            for k, (length, gap, count) in row["bottoms"].items():
                label = "cord" if k.startswith("Waist_sling") else "bottom"
                record(label + "Length", length)
                record(label + "Gap", gap)
        ms = statistics.median(r["fitMs"] for r in rows[1:])
        report[clip["name"]] = dict(
            steps=len(rows),
            affected=len(contacts),
            medianFitMs=round(ms, 2),
            peaks=peaks,
            contacts=contacts,
        )
        print(clip["name"], len(rows), len(contacts), round(ms, 2), peaks)
    (folder / "audit.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "165":
        from cloth165 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "166":
        from cloth166 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "167":
        from cloth167 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "168":
        from cloth168 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "169":
        from cloth169 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "170":
        from cloth170 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "171":
        from cloth171 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "172":
        from cloth172 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "173":
        from cloth173 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "174":
        from cloth174 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "175":
        from cloth175 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "176":
        from cloth176 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "177":
        from cloth177 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "178":
        from cloth178 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "179":
        from cloth179 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "180":
        from cloth180 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "181":
        from cloth181 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "182":
        from cloth182 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "183":
        from cloth183 import room
    elif len(sys.argv) > 2 and sys.argv[2] == "185":
        from cloth185 import room
    else:
        room = control
    audit(room / sys.argv[1])
