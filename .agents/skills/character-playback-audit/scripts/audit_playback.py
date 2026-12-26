"""Read-only cross-check of archived Amemori time415 and gait-switch captures."""

import argparse
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

FITTING = Path(__file__).resolve().parents[4] / "Art/_incoming/astraArt18/fitting"
MOUNT = FITTING / "perf414/live1798193728350602100/mount.json"
LANES = {"Left", "Right", "waist"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def check_marks(run):
    marks = run["marks"]
    require(len(marks) >= 2, "empty interval")
    for mark in marks:
        for key in ("now", "debt", "t", "initial", "paints", "steps", "body"):
            require(math.isfinite(mark[key]), f"invalid {key}")
        require(mark["debt"] >= -1e-9, "negative debt")
    first, last = marks[0], marks[-1]
    fresh = first
    gaps, redraws = [], []
    inputs = dict(run.get("inputs", []))
    for i, (a, b) in enumerate(zip(marks, marks[1:])):
        n = b["steps"] - a["steps"]
        require(b["now"] > a["now"] and b["initial"] == a["initial"], f"reset at {i}")
        require(b["paints"] == a["paints"] + 1 and n in (0, 1), f"gap at {i}")
        require(abs((b["t"] - a["t"]) * 30 - n) < 1e-6, f"clock drift at {i}")
        require(b["body"] - a["body"] == n, f"stale body at {i}")
        if n:
            gaps.append(b["now"] - fresh["now"])
            fresh = b
        else:
            require(i in inputs and a["weight"] == b["weight"], f"stale paint at {i}")
            redraws.append(i)

    count = len(gaps)
    require(count > 0, "no new poses")
    require(set(run["start"]) == set(run["end"]) == LANES, "worker set changed")
    for lane in LANES:
        a, b = run["start"][lane], run["end"][lane]
        for state in (a, b):
            require(state["errors"] == 0 and state["sent"] == state["done"], lane)
        require(b["done"] - a["done"] == count, f"incomplete {lane}")

    seconds = (last["now"] - first["now"]) / 1000
    fps = count / seconds
    start, end = first["debt"], last["debt"]
    peak = max(marks, key=lambda x: x["debt"])
    recovery = next(((m["now"] - peak["now"]) / 1000 for m in marks
                     if m["now"] >= peak["now"] and m["debt"] < 1 / 30), None)
    failures = []
    if seconds < 20:
        failures.append("short")
    if fps < 30 or abs(fps / 30 - 1) >= .003:
        failures.append("rate")
    if max(start, end) >= 1 / 30 or end - start > .001:
        failures.append("debt")
    if redraws:
        failures.append("redraw")
    return dict(seconds=seconds, frames=count, fps=fps, hz=(last["steps"] - first["steps"]) / seconds,
                start=start, end=end, peak=peak["debt"], recovery=recovery,
                median=statistics.median(gaps), p95=sorted(gaps)[math.ceil(.95*count)-1],
                worst=max(gaps), longGaps=sum(g > 2000/30 for g in gaps),
                redraws=redraws, failures=failures, passed=not failures)


def expected_draws(study, clip):
    # Both inset rings are present. From 427 four private cuff draws are gone.
    require(clip in {"chr_walk", "chr_run", "chr_getup", "chr_atk_axe_1h_dash",
                     "chr_climb_move"}, f"unknown clip draw contract: {clip}")
    calls, triangles = (432, 768056) if clip == "chr_climb_move" else (431, 767308)
    if study >= 427:
        calls -= 4
        triangles -= 14720
    return calls, triangles


def check_capture(folder, served, mount, study):
    run = read(folder / "result.json")
    require(read(folder / "mount.json") == mount, "different mount")
    require(run["view"] == [1160, 820, 1], "different viewport")
    draws = run["draws"]
    actual = draws["calls"], draws["triangles"]
    expected = expected_draws(study, run["clip"])
    require(actual == expected, f"unexpected draws {actual}")
    report = check_marks(run)
    if "inputs" in run:
        require(study >= 427 and run["clip"] == "chr_walk" and len(run["inputs"]) >= 2,
                "unexpected gait test")
        old = read(folder / "timing427.json")
        marks = run["marks"]
        by_step = {m["steps"]: m for m in marks}
        completed = []
        for i, name in run["inputs"]:
            require(0 <= i < len(marks) and name in ("walk", "run"), "bad switch")
            target = marks[i]["steps"] + 9
            if target <= marks[-1]["steps"]:
                require(abs(by_step[target]["weight"] - int(name == "run")) < 1e-6,
                        f"blend failed at {i}")
                completed.append(i)
        require(completed == old["completed"], "stale blend count")
        report.update(switches=len(run["inputs"]), completed=len(completed))
        require(old["requests"] == run["inputs"] and old["redraws"] == report["redraws"]
                and old["strictOneStepPerPaint"] == (not report["redraws"]),
                "switch receipt mismatch")
        fields = {"steps": "frames", "distinctFPS": "fps", "worstMs": "worst"}
    else:
        old = read(folder / "timing415.json")
        require(old["served"] == served and old["clip"] == run["clip"]
                and old["folder"] == folder.name and old["draws"] == draws
                and old["view"] == run["view"] and old["passed"] is report["passed"],
                "timing receipt mismatch")
        fields = {k: k for k in ("frames", "fps", "hz", "median", "p95", "worst")}
    for k in ("seconds", "start", "end", "peak"):
        fields[k] = k
    for key, name in fields.items():
        require(math.isclose(old[key], report[name], abs_tol=1e-9), f"stale {key}")
    return dict(folder=folder.name, clip=run["clip"], **report)


def audit(study):
    room = FITTING / f"cloth{study}"
    manifest = read(room / f"{study}.json")["inputs"]
    for name in ("studio.js", "amemori_sumiha.glb"):
        with (room / name).open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == manifest[name],
                    f"local file drift: {name}")
    mount = read(MOUNT)
    reports, errors, excluded = [], [], []
    for folder in sorted(room.glob("live[0-9]*")):
        try:
            served = read(folder / "served.json")
            if served["studio.js"] != manifest["studio.js"]:
                excluded.append(dict(folder=folder.name, player=served["studio.js"]))
                continue
            require(served["amemori_sumiha-astra_fit.glb"] == manifest["amemori_sumiha.glb"],
                    "different model")
            reports.append(check_capture(folder, served, mount, study))
        except (OSError, KeyError, ValueError, TypeError, IndexError) as exc:
            errors.append(f"{folder.name}: {exc}")
    if not reports:
        errors.append("no verified live interval for this player")
    return dict(study=study, player=manifest["studio.js"], model=manifest["amemori_sumiha.glb"],
                excludedCaptures=excluded, errors=errors, intervals=reports)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", type=int, choices=range(419, 429))
    try:
        result = audit(parser.parse_args().study)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    if result["errors"]:
        return 2
    return int(any(not row["passed"] for row in result["intervals"]))


if __name__ == "__main__":
    sys.exit(main())
