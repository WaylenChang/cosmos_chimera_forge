"""Measure the fitted skeleton in the playing room including gear changes."""

import sys
import numpy as np
from motion822_stage import OUT, HOME, read, write
from motion822_body import BONES, norm
from motion822_check import score


def motions(path, rows):
    names = read(path.parent / "menu.json")["names"]
    assert sorted(names) == sorted(BONES)
    order = [names.index(k) for k in BONES]
    x = np.array([r["bones"] for r in rows])[:, order]
    assert np.isfinite(x).all() and abs(norm(x) - 1).max() < 0.001
    return x


def window(rows, x, start, end):
    # Test the incoming action and any preceding sheathe/draw. Keep hip
    # relocation visible as a separate diagnostic, including origin changes.
    phase = start
    while phase > 0 and rows[phase - 1]["phase"] != "play":
        phase -= 1
    i = max(0, phase - 2)
    j = min(start + 16, end)
    step, jerk = score(x[i:j])
    hip = np.array([r["hip"] for r in rows[i:j]])
    move = float(norm(np.diff(hip, axis=0)).max() * 1000)
    for measure in (step, jerk):
        measure[2] += i - start
    return dict(
        clip=rows[start]["clip"],
        tick=rows[start]["tick"],
        start=start,
        exchange=start - phase,
        step=step,
        angularDelta=jerk,
        hipStepMm=round(move, 3),
        flag=step[0] > 45 or jerk[0] > 25,
        originReview=move > 95,
    )


def foot_drift(rows, plans):
    # The room centers the actor. Compare rig-space sole motion to the
    # predicted surface motion only on uninterrupted steps of one clip.
    out = []
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        if (
            a["phase"] != "play"
            or b["phase"] != "play"
            or b["clip"] != a["clip"]
            or b["tick"] != a["tick"] + 1
        ):
            continue
        plan = plans[b["clip"]]
        if plan["kind"] in ("entry", "off-ground"):
            continue
        for side in range(2):
            x, y = (np.asarray(row["soles"][side]) for row in (a, b))
            if max(abs(x[:, 1]).max(), abs(y[:, 1]).max()) > 0.018:
                continue
            travel = y - x + np.array(plan["beltMps"]) / 30
            mm = float(norm(travel[:, [0, 2]]).max() * 1000)
            out.append([round(mm, 3), i + 1, b["clip"], b["tick"], side])
    return dict(
        samples=len(out),
        above20mm=sum(r[0] > 20 for r in out),
        worst=sorted(out, reverse=True)[:5],
    )


def preset(path):
    record = read(path)
    rows = record.pop("rows")
    x = motions(path, rows)
    record["soleSteps"] = foot_drift(rows, read(OUT / "plans.json"))
    starts = record["starts"]
    assert [rows[i]["clip"] for i in starts] == record["want"] + record["want"][:1]
    record["checks"] = [
        window(rows, x, i, j) for i, j in zip(starts[1:], starts[2:] + [len(rows)])
    ]
    record.update(
        ticks=len(rows),
        receipt=str(path.relative_to(OUT)),
        flags=sum(r["flag"] for r in record["checks"]),
    )
    return record


def compare(study, trial):
    data = []
    for path in [study, trial]:
        rows = read(path / "motion.json")
        assert (
            not read(path / "errors.json") and not read(path / "counters.json")["bad"]
        )
        menu = read(path / "menu.json")
        assert not menu["missing"] and len(menu["presets"]) == 91
        x = motions(path / "motion.json", rows)
        events = [
            i
            for i, r in enumerate(rows)
            if i >= 43
            and r["phase"] == "play"
            and (
                rows[i - 1]["phase"] != "play"
                or r["clip"] != rows[i - 1]["clip"]
                or r["tick"] < rows[i - 1]["tick"]
            )
        ]
        data.append(
            dict(
                receipt=path.name,
                ticks=len(rows),
                events=[window(rows, x, i, len(rows)) for i in events],
                peak=score(x[43:]),
            )
        )
    a, b = data
    assert a["ticks"] == b["ticks"] == 950
    assert [[v["clip"], v["start"]] for v in a["events"]] == [
        [v["clip"], v["start"]] for v in b["events"]
    ]
    write(OUT / "mounted.json", data)
    for d in data:
        print(
            d["receipt"],
            len(d["events"]),
            d["peak"],
            "flags",
            sum(v["flag"] for v in d["events"]),
        )
        print(
            [
                (v["clip"], v["step"], v["angularDelta"])
                for v in d["events"]
                if v["flag"]
            ][:5]
        )


if __name__ == "__main__":
    compare(HOME / "821e" / sys.argv[1], OUT / sys.argv[2])
