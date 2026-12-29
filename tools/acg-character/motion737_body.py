"""Drive the original 428 two-socket staff solver with 647 outline observations."""

import json
import hashlib
from tempfile import TemporaryDirectory
from pathlib import Path
from functools import lru_cache
import csv
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import least_squares
import motion614_body as rig
from motion732_body import cue, feature, clone, SRC
from motion429_rig import require
from motion530_stage import checked

PREFIX = "chr_atk_"
OUT = rig.h.BASE / "motion737"
# Positions in mm, rotations in degrees. Columns are key, hips, body lean, yaw,
# gaze, shaft centre, cant, pitch and yaw offsets, left/right elbow guides (rad).
# fmt: off
STATIONS={
'ranged_line':[
(2,-26,775,-18,7,-9,0, -129,1123,316,24,-3,-15,1.52,1.09),
(5,-39,760,-23,9,-17,-2, -144,1138,304,29,-6,-18,1.60,.99),
(8,-37,755,-12,10,-18,-3, -153,1183,311,23,-5,-12,1.63,1.14),
(10,-26,757,2,10,-14,-3, -127,1188,337,17,-3,-6,1.62,1.28),
(12,-12,763,18,10,-8,-2, -96,1184,370,14,-1,-2,1.64,1.33),
(14,2,767,32,11,-4,0, -75,1166,415,17,0,0,1.60,1.37),
(15.5,6,762,29,10,-5,0, -83,1180,385,19,-4,1,1.62,1.36),
(18,3,764,24,9,-7,1, -86,1150,380,17,0,-1,1.63,1.38),
(23,-7,775,9,8,-8,2, -106,1128,343,19,1,-5,1.54,1.25)],
'ranged_cone':[
(3,-29,770,-15,8,-14,-1, -145,1156,300,26,-5,-17,1.58,1.14),
(6,-42,751,-22,10,-22,0, -168,1146,299,31,-7,-21,1.64,.96),
(8,-44,740,-16,12,-24,2, -169,1116,313,32,-8,-23,1.67,.90),
(10,-32,732,-2,14,-18,2, -144,1091,337,30,-5,-19,1.64,.98),
(12,-14,731,17,14,-9,2, -108,1090,372,27,-3,-11,1.63,1.12),
(14,10,735,29,14,4,2, -47,1102,413,23,0,0,1.59,1.24),
(16.5,32,745,28,11,18,1, 52,1153,383,9,-4,16,1.52,1.35),
(19.5,31,749,21,10,19,1, 61,1166,346,5,-3,20,1.47,1.37),
(23,7,762,6,8,5,2, -22,1123,349,12,-1,4,1.54,1.35)],
'burst_target':[
(4,-30,772,-12,8,-11,-1, -142,1149,292,24,-5,-12,1.58,1.17),
(7,-39,768,-21,6,-17,-4, -158,1209,264,22,-11,-10,1.64,1.25),
(10,-36,785,-17,3,-16,-7, -143,1275,262,16,-13,-6,1.65,1.34),
(13,-23,791,-5,4,-11,-6, -114,1291,302,14,-9,-3,1.64,1.40),
(14.5,-16,790,2,5,-10,-4, -108,1284,312,14,-7,-2,1.64,1.42),
(16,-6,778,16,8,-6,1, -89,1205,362,15,0,0,1.60,1.42),
(18,6,751,33,13,-4,5, -71,1101,396,13,0,0,1.56,1.36),
(20,10,746,38,14,-3,6, -65,1073,393,14,2,1,1.53,1.35),
(23,6,755,30,12,-4,4, -78,1105,376,16,0,-1,1.56,1.32),
(28,-6,773,12,8,-6,3, -97,1136,352,18,-1,-6,1.55,1.28)]}
# fmt: on
CLIPS = {m: rig.CLIPS[m] for m in STATIONS}
READY = np.array([*rig.READY, -45, 1.47, 37, 1.15])


@lru_cache(None)
def trace(mode):
    with SRC.open(encoding="utf-8-sig") as f:
        samples = [
            dict(
                f30=int(r["f30"]),
                phase=r["phase"],
                key=int(r["design_key"]),
                url=r["url"],
                region=r["target_region"],
                side_A=r["side_A"],
                side_B=r["side_B"],
                uncertainty=r["uncertainty"],
                A=feature(r, "A"),
                B=feature(r, "B"),
            )
            for r in csv.DictReader(f)
            if r["study"] == "614" and r["clip"] == PREFIX + mode
        ]
    require(len(samples) > 0, "Missing trace")
    return samples


def control(mode, station, observed=True):
    k, x, y, z, lean, yaw, head, cx, cy, cz, rake, pitch, turn, left, right = station
    src = trace(mode) if observed else []
    lift, fold, span = cue(src, k, "A")
    support, fold_b, span_b = cue(src, k, "B")
    # Screen-left and right grips are ambiguous in the line take. Use their
    # separation for the carry diagonal without inverting the hand stack.
    y -= 5 * fold
    z += 3 * span
    lean -= 2 * lift
    head -= 3 * lift
    yaw += 3 * span - 2 * fold
    x += 3 * span
    cx += 12 * span - 6 * fold
    cy += 54 * lift + 7 * support
    cz += 14 * span - 13 * fold
    rake += 4 * abs(support - lift) - 2 * span + 3 * fold_b
    if k != CLIPS[mode][1] and not (mode == "burst_target" and k == 18):
        turn += 2 * span - 2 * span_b
        pitch -= 4 * lift
    left += 0.04 * fold + 0.03 * support
    right += 0.06 * span - 0.10 * lift
    return np.array(
        [
            x / 1000,
            y / 1000,
            z / 1000,
            lean,
            yaw,
            head,
            cx / 1000,
            cy / 1000,
            cz / 1000,
            rake,
            pitch,
            turn,
            -53,
            left,
            34,
            right,
        ]
    )


def fit(cfg, mode, row):
    # Refit hand headings and elbow planes to both rigid contacts before solving.
    start = row[12:].copy()

    def evaluate(a):
        r = row.copy()
        r[12:] = a
        metrics = rig.frame(cfg, mode, r)[2]
        values = []
        for s in ("Left", "Right"):
            m = metrics[s]
            values.extend(
                [m["wrist"], max(0, abs(m["twist"]) - 75), max(0, m["elbow"] - 152)]
            )
        return np.r_[values, (a - start) * [0.25, 44, 0.25, 44]]

    row[12:] = least_squares(
        evaluate, start, max_nfev=6, bounds=([-80, 1.1, 8, 0.62], [-29, 1.76, 62, 1.55])
    ).x
    return row


def solve():
    raw, doc, arr = rig.read(rig.SOURCE)
    require(hashlib.sha256(raw).hexdigest() == rig.h.MODEL, "428 bind")
    cfg = rig.calibration(doc, arr)
    dest = OUT / "body"
    dest.mkdir(exist_ok=True, parents=True)
    report = {}
    for mode, (n, spawn) in CLIPS.items():
        stations = []
        rows = {0: READY}
        for station in STATIONS[mode]:
            key = station[0]
            row = fit(cfg, mode, control(mode, station))
            base = control(mode, station, False)
            # Keep the fitted hand headings and plane correction for both tests.
            base[12:] += row[12:] - control(mode, station)[12:]
            pos, _, metrics, _, _ = rig.frame(cfg, mode, row)
            neutral = rig.frame(cfg, mode, base)[0]
            diff = {
                b: float(np.linalg.norm(pos[b] - neutral[b]) * 1000)
                for b in ("Hips", "Head", "LeftHand", "RightHand")
            }
            p = {
                s: {
                    b: (pos[s + b] * 1000).tolist()
                    for b in ("UpperArm", "LowerArm", "Hand")
                }
                for s in rig.h.SIDES
            }
            stations.append(
                dict(
                    key=key,
                    control=row.tolist(),
                    A=cue(trace(mode), key, "A").tolist(),
                    B=cue(trace(mode), key, "B").tolist(),
                    delta_mm=diff,
                    positions_mm=p,
                    joints=metrics,
                )
            )
            rows[key] = row
        rows[n - 1] = READY
        require(
            max(v["delta_mm"]["RightHand"] for v in stations) > 5, "No visible input"
        )
        curve = PchipInterpolator(list(rows), list(rows.values()))

        def plan(m, g, c=curve):
            return c(g)

        tmp = dest / "events.json"
        clone(rig.solve, OUT=dest, CLIPS={mode: (n, spawn)}, plan=plan)(doc, arr)
        events = json.loads(tmp.read_bytes())
        report[mode] = dict(
            source=trace(mode), stations=stations, events=events[PREFIX + mode]
        )
        (OUT / "inputs.json").write_text(
            json.dumps(
                dict(
                    bind=rig.h.MODEL,
                    csv=hashlib.sha256(SRC.read_bytes()).hexdigest(),
                    clips=report,
                ),
                indent=2,
            ),
            encoding="utf8",
        )
        tmp.write_text(
            json.dumps({PREFIX + k: v["events"] for k, v in report.items()}, indent=2),
            encoding="utf8",
        )
        with TemporaryDirectory(dir=OUT) as scratch:
            checked(dest, Path(scratch), PREFIX + mode, n)
        print(mode, "pass", flush=True)


if __name__ == "__main__":
    solve()
