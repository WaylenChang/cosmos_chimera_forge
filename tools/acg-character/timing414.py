"""Compare complete, uninterrupted 1x intervals against the mounted 412 room."""
import argparse
import json
import statistics
import time

import stage412
import stage414
from live413 import measure, summarize
from measure328 import read
from stage414 import ROOM, release


def validate(path):
    marks = read(path, "result")["marks"]
    for a, b in zip(marks, marks[1:]):
        d = {k:v-a["transfer"][k] for k, v in b["transfer"].items()}
        release.require(d["sent"] == d["done"] == d["trial"] == d["used"] == 1, "Incomplete concurrent step")
        release.require(d["local"] == d["stalled"] == d["veto"] == d["restored"] == 0, "Unexpected recovery")
        release.require(d["compact"] == 1652 and d["write"] == d["expanded"] == 18696, "Sleeve shape")
        release.require(d["rows"] == 31225 and d["panelReuse"] == 3, "Lower shape")
        release.require(b["worker"]["completed"]-a["worker"]["completed"] == 2, "Sleeve fallback")
        release.require(b["waist"]["sharedRows412"]-a["waist"]["sharedRows412"] == 26670, "Waist drift")
        release.require(b["stage412"]["accepted412"]-a["stage412"]["accepted412"] == 1, "Pressure drift")


def compare(paths=()):
    stage412.check(live=True)
    stage414.check(live=True)
    cameras, rows = {}, []
    for j, room in enumerate((stage412.ROOM, ROOM, ROOM, stage412.ROOM)):
        if j < len(paths):
            name = paths[j]
            release.require(name.startswith("live") and name[4:].isdigit(), "Expected timing directory")
            row = summarize(room/name, cameras)
        else:
            row = measure(room, cameras)
        if room == ROOM:
            validate(room/row["receipt"])
        rows.append(row)
    means = {k: statistics.mean(r["fps"] for r in rows if r["version"] == k) for k in (412,414)}
    report = dict(means=means, relative=means[414]/means[412]-1, trials=rows)
    dest=ROOM/("timing"+str(time.time_ns())+".json")
    dest.write_text(json.dumps(report, indent=2), encoding="utf8")
    print(dest, means, report["relative"], flush=True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("receipts", nargs="*")
    compare(parser.parse_args().receipts)
