"""Supervise the actual 820 room controls. Keep partial receipts on failure."""

import os
import sys
import time
import subprocess
from itertools import groupby
from pathlib import Path
from motion820_stage import (
    TAG,
    HERE,
    OUT,
    META,
    STAGE,
    verify,
    read,
    write,
    c,
    digest,
    m,
)
import motion794_review as monitor
import numpy as np

BATCH = OUT / os.environ.get("BATCH820", "movement")
LOG = BATCH / "progress.log"
monitor.LOG = LOG
monitor.OUT = BATCH
log = monitor.log


def summarize(rows):
    # Exclude draw/holster samples, even if the idle time of a newly
    # mounted object already reports the next clip name.
    data = rows[next(i for i, r in enumerate(rows) if r["local"] == 15) :]
    groups = [list(g) for _, g in groupby(data, lambda r: r["name"])]
    out = {}
    for a, b in zip(groups, groups[1:]):
        start, end = a[-1], b[0]
        if not any(r["name"].startswith("chr_def_") for r in (start, end)):
            continue
        assert end["local"] == 0 and end["from"] == start["name"]
        assert [r["local"] for r in b] == list(range(len(b)))
        assert not b[-1].get("span"), (start["name"], end["name"])
        path = [start] + b
        name = start["name"] + " -> " + end["name"]
        assert name not in out
        report = out[name] = dict(
            samples=len(path), span=end["span"], delay=end["delay"], sides={}
        )
        for side in ("Left", "Right"):
            hands = [r[side] for r in path]

            def step(key):
                pts = np.array([r[key] for r in hands])
                d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
                return round(1000 * d[0], 3), round(1000 * d.max(), 3)

            angles = np.array([[h["wrist"], h["elbow"]] for h in hands])
            assert np.isfinite(angles).all()
            report["sides"][side] = dict(
                wrist=round(angles[:, 0].max(), 2),
                elbow=[round(f(angles[:, 1]), 2) for f in (min, max)],
                hand_mm=step("h"),
                elbow_mm=step("e"),
                relative_mm=step("g") if all("g" in h for h in hands) else None,
            )
        if "arm" in start:
            keys = list(start["arm"])
            q = np.array([[r["arm"][k] for k in keys] for r in path])
            assert (
                np.isfinite(q).all() and abs(np.linalg.norm(q, axis=2) - 1).max() < 1e-4
            )
            delta = 2 * np.degrees(
                np.arccos(np.abs((q[:-1] * q[1:]).sum(2)).clip(0, 1))
            )
            for group, ids in [
                (
                    "arms",
                    [
                        i
                        for i, k in enumerate(keys)
                        if k.endswith(("Arm", "Hand", "Shoulder"))
                    ],
                ),
                (
                    "digits",
                    [
                        i
                        for i, k in enumerate(keys)
                        if k.endswith(("Proximal", "Intermediate", "Distal"))
                    ],
                ),
                (
                    "other",
                    [
                        i
                        for i, k in enumerate(keys)
                        if k.endswith(("Leg", "Foot", "Head", "Neck", "Spine", "Chest"))
                    ],
                ),
            ]:
                x = delta[:, ids]
                i, j = np.unravel_index(x.argmax(), x.shape)
                report[group] = dict(
                    deg=round(x[i, j], 2), joint=keys[ids[j]], tick=int(i)
                )
    assert len(out) in (2, 4, 6, 18)
    return out


def write_report(results):
    lines = [
        "# " + TAG.upper() + " movement checks",
        "",
        "Dressed actor at 30 Hz using the room buttons. Each row covers the completed routes only. Wrist bend is the angle between the forearm and the longitudinal hand axis. The arm column measures peak adjacent local rotation, including the hand. The seam is the largest absolute hand displacement between the last outgoing pose and incoming tick zero. These values cannot certify anatomical limits, finger pressure, visibility or contact.",
        "",
        "| Loadout | Routes | Left wrist ° | Right wrist ° | Arm step ° | Finger step ° | Other step ° | Seam mm |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for key, out in results.items():
        rows = list(out.values())
        values = [max(x["sides"][d]["wrist"] for x in rows) for d in ("Left", "Right")]
        values += [max(x[n]["deg"] for x in rows) for n in ("arms", "digits", "other")]
        values += [max(d["hand_mm"][0] for x in rows for d in x["sides"].values())]
        lines.append(
            "| "
            + key
            + " | "
            + str(len(out))
            + " | "
            + " | ".join(map(str, values))
            + " |"
        )
    lines.extend(
        [
            "",
            "## Largest changes for review",
            "",
            "Compare the raw route before interpreting a peak. Weapon-space travel includes deliberate slides. A free hand or independently mounted second item has no fixed relation to the primary object.",
            "",
        ]
    )
    for label, score in (
        (
            "Wrist bend (degrees)",
            lambda x: max(y["wrist"] for y in x["sides"].values()),
        ),
        ("Arm step (degrees)", lambda x: x["arms"]["deg"]),
        ("Finger step (degrees)", lambda x: x["digits"]["deg"]),
        ("Hand step (mm)", lambda x: max(y["hand_mm"][1] for y in x["sides"].values())),
        (
            "Seam displacement (mm)",
            lambda x: max(y["hand_mm"][0] for y in x["sides"].values()),
        ),
    ):
        worst = sorted(
            (
                (max((score(r), n) for n, r in group.items()))
                for group in results.values()
            ),
            reverse=True,
        )[:5]
        lines.extend(
            ["### " + label, ""]
            + [f"- {value:.3f} · {name}" for value, name in worst]
            + [""]
        )
    target = BATCH / "movement.md"
    temp = target.with_suffix(".partial")
    temp.write_text("\n".join(lines) + "\n", encoding="utf8")
    temp.replace(target)


def work():
    log("Verifying live player, model and controls", TAG)
    verify()
    pins = read(META)
    write(BATCH / "pins.json", pins)
    menu = c.catalog((STAGE / "studio.js").read_text("utf8"), "combat794")[2]
    stems = list(
        dict.fromkeys(v["stem"] for v in menu.values() if v.get("mode") == "block")
    )
    assert len(stems) == 40
    assert Path(HERE / "motion820_matrix.cjs").exists()
    results = {}
    receipts = {}
    # A new room tab for each group avoids crossing unsupported item swaps.
    # All tabs use the same existing Chrome session. Never launch Chrome here.
    start = stems.index("blowgun_shot")
    for group in (stems[start:], stems[:12], stems[12:25], stems[25:start]):
        env = {
            **os.environ,
            "STEMS820": ",".join(group),
            "GAIT812": "adv_" + group[0] + "_walk",
        }
        log("Loading", group[0], len(group), "loadouts")
        with subprocess.Popen(
            ["node", str(HERE / "motion820_matrix.cjs"), TAG, "grid"],
            env=env,
            cwd=HERE,
            stdout=subprocess.PIPE,
            encoding="utf8",
        ) as proc:
            folder = Path(proc.stdout.readline().strip())
            assert folder.parent.resolve() == OUT.resolve() and folder.name.startswith(
                "check-"
            )
            log("Recorder", proc.pid, folder)
            for line in proc.stdout:
                log(line.strip())
                stem = line.split()[0]
                if stem not in group:
                    continue
                assert stem not in results
                rows = read(folder / (stem + ".json"))
                data = summarize(rows)
                assert len(data) == 18
                results[stem] = data
                receipts[stem] = folder.name
                write(BATCH / "receipts.json", receipts)
                write(BATCH / "routes.json", results)
                write_report(results)
                log("Completed", len(results), "/", len(stems), stem)
            assert proc.wait(timeout=10) == 0
        assert not read(folder / "errors.json")
    assert set(results) == set(stems)
    assert all(digest(STAGE / k) == pins["inputs"][k] for k in ("studio.js", m.MODEL))
    log(
        "All 40 loadouts recorded. Review contact, joint outliers and live timing separately."
    )


def supervise():
    BATCH.mkdir(exist_ok=False)
    write_report({})
    log("Supervisor", os.getpid())
    try:
        with (BATCH / "worker.log").open("w", encoding="utf8") as f:
            p = subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    "-X",
                    "utf8",
                    "-u",
                    str(Path(__file__).resolve()),
                    "--worker",
                ],
                stdout=f,
                stderr=subprocess.STDOUT,
                cwd=HERE,
            )
            log("Worker", p.pid)
            while p.poll() is None:
                if time.time() - LOG.stat().st_mtime > 240:
                    raise TimeoutError(
                        "No receipt for 240 s. Check the recorder before restarting."
                    )
                time.sleep(3)
            if p.returncode:
                raise RuntimeError(
                    f"Review worker exited with code {p.returncode}. See worker.log."
                )
            log("Worker completed")
    except BaseException:
        monitor.alert()
        raise


if __name__ == "__main__":
    if "--worker" in sys.argv:
        work()
    else:
        supervise()
