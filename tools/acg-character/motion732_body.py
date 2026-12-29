"""428 dual casts, driven by visible silhouette features from study 647."""

from pathlib import Path
from types import FunctionType
from functools import lru_cache
from tempfile import TemporaryDirectory
import hashlib
import json
import csv
import numpy as np
import motion608_body as rig
from motion530_stage import checked
from scipy.interpolate import PchipInterpolator
from motion429_rig import require

OUT = rig.h.BASE / "motion732"
SRC = rig.h.BASE / "motion647/observations.csv"
PREFIX = "chr_atk_ranged_"


def clone(f, **attrs):
    return FunctionType(
        f.__code__, dict(f.__globals__, **attrs), f.__name__, f.__defaults__
    )


def feature(r, side):
    if r[side + "_evidence"] != "outline":
        return None
    pts = np.array(
        [r[side + "_" + k].split("/") for k in ("shoulder", "elbow", "wrist")], float
    )
    u, v = np.diff(pts, axis=0)
    length = np.linalg.norm(u) + np.linalg.norm(v)
    span = np.linalg.norm(u + v)
    # Short and foreshortened limbs convey less 3D information.
    return dict(
        f30=int(r["f30"]),
        key=int(r["design_key"]),
        pixels=pts.tolist(),
        weight=float(min(1, length / 27)),
        lift=float(-(u + v)[1] / length),
        fold=float(1 - span / length),
        span=float(abs((u + v)[0]) / length),
    )


@lru_cache(None)
def trace(kind):
    rows = [
        r
        for r in csv.DictReader(SRC.open(encoding="utf-8-sig"))
        if r["study"] == "608" and r["clip"] == PREFIX + kind
    ]
    require(len(rows) > 0, "No observation")
    return [
        dict(
            f30=r["f30"],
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
        for r in rows
    ]


def cue(samples, k, role):
    # A missing arm never supplies a coordinate. Adjacent outlines influence
    # authored waypoints through a two-frame temporal support radius.
    x = np.zeros(3)
    w = 0.0
    for row in samples:
        f = row[role]
        if f is None or abs(k - f["key"]) > 2:
            continue
        weight = np.exp(-0.5 * ((k - f["key"]) / 1.24) ** 2)
        x += weight * f["weight"] * np.array([f["lift"], f["fold"], f["span"]])
        w += weight
    return x / max(1.0, w)


# Fresh design stations. Key, lateral/vertical/forward hip mm, lean/turn/look,
# active azimuth/elevation/cant/flex/outward plane, other azimuth/elevation/flex.
# Only the entry seam, equipment dimensions and event contract are shared.
# fmt: off
STATIONS={
'line_r':[
 (4,-15,775,-24, 10,14,3, 14,-11,8,75,33, 11,-13,64),
 (7,-9,768,-7, 12,3,2, 6,1,5,56,26, 19,-7,69),
 (10,14,774,19, 9,-14,0, 1,-2,3,31,18, 21,-10,76),
 (11,23,779,23, 9,-19,0, 0,0,3,23,18, 23,-13,82),
 (12.5,20,776,14, 8,-16,-1, 1,8,7,31,24, 24,-15,84),
 (15,15,780,10, 9,-13,1, 0,1,4,30,20, 20,-13,79),
 (18,11,784,4, 7,-7,2, 4,-6,5,46,26, 16,-14,75)],
'line_l':[
 (4,-11,782,-21, 8,10,2, 12,-12,6,80,28, 16,-11,65),
 (6,-17,765,-16, 11,12,2, 16,-5,9,73,36, 17,-10,63),
 (9,4,766,6, 12,-8,1, 4,2,7,45,27, 20,-13,74),
 (11,20,773,21, 10,-17,0, 0,0,4,26,19, 23,-17,83),
 (12,24,775,22, 9,-20,-1, 1,5,6,30,21, 25,-18,85),
 (13.5,22,777,17, 9,-17,0, 0,1,5,28,19, 22,-16,82),
 (18,8,782,4, 8,-5,2, 3,-6,6,49,25, 14,-13,71)],
'cone_r':[
 (3,-16,772,-18, 8,11,3, 16,7,12,66,38, 11,-12,61),
 (5,-30,754,-28, 10,18,1, 24,14,17,60,45, 8,-6,57),
 (7,-32,741,-26, 13,21,1, 27,10,21,60,48, 7,-5,59),
 (9,-19,732,-11, 14,9,2, 17,1,20,49,43, 14,-8,68),
 (10.5,-4,729,4, 15,-5,1, 8,0,15,38,38, 19,-11,75),
 (12,16,735,18, 13,-18,0, 0,0,11,33,36, 25,-17,82),
 (14,31,740,19, 11,-25,1, -9,9,18,44,45, 30,-20,86),
 (17,23,755,10, 10,-15,2, -4,0,11,47,35, 24,-16,82),
 (20,10,773,0, 8,-6,3, 4,-8,7,55,27, 18,-15,73)],
'cone_l':[
 (4,-14,769,-18, 9,12,3, 15,-3,10,74,35, 11,-13,66),
 (6,-23,750,-28, 12,19,2, 25,4,18,66,43, 10,-7,60),
 (8,-26,736,-20, 11,17,0, 23,9,19,51,44, 13,-7,65),
 (9,-22,730,-12, 11,10,-1, 18,11,19,46,43, 16,-10,70),
 (10,-12,727,-4, 12,2,-1, 11,8,15,41,39, 19,-14,77),
 (12,15,727,14, 14,-17,0, 0,0,10,31,34, 27,-19,84),
 (13.5,25,733,20, 13,-24,1, -7,7,15,43,41, 30,-21,87),
 (16,23,748,16, 11,-21,2, -6,3,14,40,39, 26,-18,81),
 (20,7,770,2, 9,-5,3, 4,-7,8,55,27, 17,-15,76)],
'arc_r':[
 (2,-6,784,-11, 7,8,2, 8,-11,8,66,26, 10,-14,68),
 (5,-22,763,-27, 9,16,0, 15,-3,10,71,34, 10,-8,64),
 (8,-32,746,-31, 6,20,-6, 20,15,14,70,41, 9,-5,62),
 (10,-25,747,-21, 2,12,-10, 14,24,11,62,37, 14,-10,67),
 (13,4,778,8, -2,-9,-15, 2,31,6,39,25, 20,-17,79),
 (14,15,787,13, -3,-16,-16, 0,32,4,30,22, 24,-19,83),
 (15.5,21,789,10, -4,-17,-17, 2,40,9,38,26, 26,-20,87),
 (17.5,20,781,16, 0,-15,-13, 2,29,7,37,24, 24,-17,84),
 (22,10,773,6, 8,-6,0, 6,-1,9,54,29, 17,-13,74)],
'arc_l':[
 (4,-14,770,-20, 6,10,-5, 17,12,11,63,33, 15,-14,70),
 (8,-30,751,-32, 0,15,-13, 22,44,11,46,30, 17,-16,72),
 (10,-28,754,-27, -4,11,-17, 19,48,9,39,26, 19,-17,73),
 (12,-13,764,-12, -5,2,-17, 14,45,9,37,24, 21,-16,78),
 (13,-1,777,0, -4,-6,-16, 7,39,7,35,22, 23,-17,81),
 (14,12,785,12, -2,-14,-14, 0,32,5,31,19, 25,-19,84),
 (15,20,787,19, 1,-18,-11, -3,26,7,34,23, 26,-19,85),
 (16.5,24,783,20, 5,-20,-7, -4,14,10,38,28, 24,-18,83),
 (19,20,775,14, 8,-14,-2, 0,3,10,45,31, 21,-15,78),
 (22,10,777,4, 9,-6,2, 5,-4,8,54,28, 16,-14,72)]}
# fmt: on


def waypoints(mode, side, observe=True):
    kind = mode + "_" + side[0].lower()
    n, spawn, _ = rig.TYPES[mode]
    rows = {0: rig.READY}
    for (
        k,
        x,
        y,
        z,
        lean,
        yaw,
        look,
        az,
        alt,
        cant,
        flex,
        wing,
        baz,
        balt,
        bflex,
    ) in STATIONS[kind]:
        rowsrc = trace(kind) if observe else []
        lift, fold, span = cue(rowsrc, k, "A")
        other, bfold, bspan = cue(rowsrc, k, "B")
        t = abs(spawn - k)
        nearness = np.exp(-0.5 * (t / 3) ** 2)
        if k != spawn:
            alt += 14 * lift
            az += 2.5 * span
        flex += 17 * fold - 6 * span - 6 * lift
        wing += 4 * span - 3 * lift
        # Counterbalance the raised firing side through the torso and legs.
        y -= 5 * fold + 3 * span
        x -= 4 * lift
        z += 5 * span
        lean -= 3 * lift
        yaw += 3 * fold - 2 * span
        look -= 2 * lift
        balt += 10 * other - 2 * lift
        bflex += 13 * bfold - 4 * bspan
        baz += 4 * bspan
        control = [
            x / 1000,
            y / 1000,
            z / 1000,
            lean,
            yaw,
            look,
            az,
            alt,
            cant,
            flex,
            wing,
            -4 + 3 * nearness,
            1 + 0.07 * cant,
            baz,
            balt,
            6 + 0.45 * baz,
            bflex,
            15 + 1.12 * baz,
            -4 - bspan,
            1 + 0.09 * baz,
        ]
        rows[k] = control
    rows[n - 1] = rig.READY
    return rows


def plan(mode, side, grid):
    rows = waypoints(mode, side)
    return PchipInterpolator(list(rows), list(rows.values()))(grid)


def solve():
    raw, doc, arr = rig.read(rig.SOURCE)
    require(hashlib.sha256(raw).hexdigest() == rig.h.MODEL, "428 digest")
    cfg = rig.calibration(doc, arr)
    dest = OUT / "body"
    dest.mkdir(parents=True, exist_ok=True)
    build = clone(rig.build, plan=plan)
    clone(rig.solve, build=build, OUT=dest)(doc, arr)
    report = {}
    for kind in STATIONS:
        mode, letter = kind.split("_")
        side = "Left" if letter == "l" else "Right"
        n, spawn, _ = rig.TYPES[mode]
        with TemporaryDirectory(dir=OUT) as scratch:
            checked(dest, Path(scratch), PREFIX + kind, n)
        base = waypoints(mode, side, False)
        stations = []
        for k, control in waypoints(mode, side).items():
            p, q, metrics, _ = rig.frame(cfg, control, mode, side, k)
            neutral = rig.frame(cfg, base[k], mode, side, k)[0]
            delta = {
                b: float(np.linalg.norm(p[b] - neutral[b]) * 1000)
                for b in ("Hips", "LeftHand", "RightHand", "Head")
            }
            positions = {
                s: {
                    b: (1000 * p[s + b]).tolist()
                    for b in ("UpperArm", "LowerArm", "Hand")
                }
                for s in rig.h.SIDES
            }
            stations.append(
                dict(
                    key=k,
                    A=cue(trace(kind), k, "A").tolist(),
                    B=cue(trace(kind), k, "B").tolist(),
                    control=control,
                    delta_mm=delta,
                    measured_positions_mm=positions,
                    joints=metrics,
                )
            )
        require(
            max(t["delta_mm"][side + "Hand"] for t in stations) > 3,
            "measurement did not influence casting hand",
        )
        report[kind] = dict(source=trace(kind), stations=stations)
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


if __name__ == "__main__":
    solve()
