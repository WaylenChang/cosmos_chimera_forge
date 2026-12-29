"""Bounded, supervised live checks in the existing debug browser."""

from motion816_stage import HOME, OUT, TAG, read, write, verify, patch, STAGE
from motion816_probe import run
import motion794_review as monitor
import motion812_evidence as gate
import motion815_launches as launches
import os
import sys
import json

batch = os.environ.get("BATCH816", "review")
dest = OUT / batch
monitor.OUT, monitor.LOG, monitor.__file__ = dest, dest / "review.log", __file__


def worker():
    report = []
    monitor.log("Checking live files", TAG)
    verify()
    for name in json.loads(os.environ["TASK816"]):
        monitor.log("Starting", name)
        folder = run(name)
        row = dict(tag=TAG, task=name, receipt=folder.name)
        if name == "shots":
            monitor.log(
                "Diagnostic",
                read(folder / "boundary.json"),
                read(folder / "counts.json"),
            )
        else:
            row.update(read(folder / "summary.json"))
            with patch.object(gate, "HOME", HOME):
                row["screen"] = gate.timing(TAG, row)
            monitor.log(
                name,
                "cold",
                row["cold"]["fps"],
                "warm",
                row["warm"]["fps"],
                "max ms",
                row["cold"]["worst"],
                "gaps",
                row["cold"]["late"],
                "continuous",
                row["continuous"],
            )
        report.append(row)
        write(dest / "review.json", report)
        monitor.log("Recorded", folder.name)
    if any("cold" in r for r in report):
        with (
            patch.multiple(launches, OUT=OUT, STAGE=STAGE),
            patch.dict(os.environ, {"BATCH815": batch}),
        ):
            launches.audit()
    monitor.log("Completed", len(report), "checks")


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        assert sys.argv[1:]
        dest.mkdir(exist_ok=False)
        os.environ["TASK816"] = json.dumps(sys.argv[1:])
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
