"""Use the unmodified 812 cold, warm and pacing gates in a dedicated tab."""

import os, sys, subprocess, json, threading
from unittest.mock import patch
from motion815_stage import TAG, HOME, OUT, verify, read, write, once
import motion814_probe as probe
import motion814_review as monitor814
import motion814_results as results
import motion794_review as monitor
import motion812_evidence as gate
import motion812_compare as parity

DEST = OUT / os.getenv("BATCH815", "timing")
monitor.OUT, monitor.LOG, monitor.__file__ = DEST, DEST / "review.log", __file__


def run(name):
    script = probe.CHECK.read_text("utf8")
    assert probe.digest(probe.CHECK).startswith("49f06e47")
    script = once(script, "811|812[a-z]?", "815[a-z]?")
    script = once(script, "home,'motion812',tag", "home,'motion815',tag")
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("GAIT812", "SHOTS812", "TRACE812", "PARITY812")
    }
    preset = "" if name in ("walk", "parity", "shots") else name
    if name == "parity":
        env.update(PARITY812="1", GAIT812="walk")
    if name == "shots":
        script = once(
            script,
            "  if(preset)await ev",
            "  return await require('./motion815_views.cjs')({ev,send,save,delay,out});\n  if(preset)await ev",
        )
    before = set(OUT.glob("check-*"))
    subprocess.run(
        ["node", "-e", script, "815", TAG, preset, "726"],
        check=True,
        env=env,
        cwd=probe.HERE,
        timeout=215,
    )
    (folder,) = set(OUT.glob("check-*")) - before
    assert read(folder / "errors.json") == []
    return folder


def worker():
    monitor.log("Verifying", TAG)
    verify()
    receipt = []
    for name in json.loads(os.environ["TASK815"]):
        monitor.log("Starting", name)
        done = threading.Event()
        cpu = []
        observer = threading.Thread(
            target=monitor814.load, args=(done, cpu), daemon=True
        )
        observer.start()
        try:
            folder = run(name)
        finally:
            done.set()
            observer.join()
        write(folder / "host.json", cpu)
        row = dict(task=name, tag=TAG, receipt=folder.name)
        if name == "parity":
            with patch.multiple(parity, HOME=HOME.parent, OUT=DEST):
                parity.compare(
                    "motion814/814d/check-1798384195995",
                    "motion815/" + TAG + "/" + folder.name,
                )
        if (folder / "summary.json").exists():
            row.update(read(folder / "summary.json"))
            with patch.object(gate, "HOME", HOME):
                row["screen"] = gate.timing(TAG, row)
            samples = sorted(v for _, v in cpu)
            row["cpu"] = dict(median=samples[len(samples) // 2], peak=samples[-1])
            monitor.log(
                name,
                "Cold",
                round(row["cold"]["fps"], 5),
                "Warm",
                round(row["warm"]["fps"], 5),
                "Worst",
                round(row["cold"]["worst"], 3),
                "Long gaps",
                row["cold"]["late"],
                "Continuous",
                row["continuous"],
                row["cpu"],
            )
        receipt.append(row)
        write(DEST / "review.json", receipt)
        with patch.object(results, "HOME", HOME):
            results.summary(DEST)
        monitor.log("Recorded", folder.name)
    verify()
    monitor.log("Completed", len(receipt), "tests")


if __name__ == "__main__":
    if "--worker" in sys.argv:
        worker()
    else:
        assert sys.argv[1:]
        DEST.mkdir(exist_ok=False)
        os.environ["TASK815"] = json.dumps(sys.argv[1:])
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
