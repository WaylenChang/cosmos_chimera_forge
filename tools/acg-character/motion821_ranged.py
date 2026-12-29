"""Amemori 821. Drive close strikes through the carried item, preserve shot cues."""

from functools import lru_cache
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation
from motion817_carry import mount, world, mv, tr, matrix
from motion815_mobile import primary, paired, ease

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming"


def owns(r):
    return r["family"] == "mobile"


@lru_cache(maxsize=1)
def standing():
    # The stand-alone shots have no GLB event. Use the authored release map.
    rows = json.loads((ROOT / "motion794/mobile/trial.json").read_bytes())
    return {r["template"]: int(r["cue"].split("@")[1].split()[0]) for r in rows}


def impulse(x, span):
    # Odd through contact. Position, velocity and acceleration are zero at
    # the outside joins. Unit magnitude at +/- span/sqrt(7).
    u = np.clip(x / span, -1, 1)
    return u * (1 - u * u) ** 3 * (7 / 6) ** 3 * np.sqrt(7)


def angles(r, tick, event, prefix):
    x = tick - event
    d = r.get("direction")
    close = r["mode"] in ("rise", "sweep_l", "sweep_r") or d in (
        "backward",
        "left",
        "right",
    )
    gain = 1 if r["mode"] in ("rise", "sweep_l", "sweep_r") else 0.76
    side = -1 if primary(r) == "Left" else 1
    if close:
        # Let the legs lead a slower load, cross quickly on a pitched arc
        # and carry the head past contact. Avoid a straight extension.
        span = min(20 if paired(r) else 19, event - prefix)
        wave = gain * impulse(x, span)
        if r["mode"] == "rise" or d == "backward":
            pitch = -wave * (6.5 if paired(r) else 8.0)
            yaw = wave * side * 2.2
        else:
            sign = -1 if r["mode"] == "sweep_r" or d == "right" else 1
            yaw = sign * wave * (6 if paired(r) else 7.5)
            pitch = -0.8 * wave
    else:
        # A single controlled transfer into the rear support. Repeated fire
        # already has its own rapid movement. Never add extra firing beats.
        cam = r["camera"]
        stock = cam in (609, 619)
        brace = 0.90 if stock else 0.55
        if cam == 446:
            brace = 0.34
        if cam in (546, 627, 628, 633):
            brace = 1.35 if cam != 628 else 0.26
        start = max(prefix + 1, event - 9, 36 if r["mode"] == "roll" else 0)
        assert start < event - 2
        load = ease(tick, start, (start + event) / 2) - ease(
            tick, (start + event) / 2, event
        )
        pitch = brace * load
        yaw = -side * brace * (1.5 if cam in (546, 627, 633) else 0.32) * load
        if cam in (605, 609, 612, 619) and r["stem"] not in (
            "smg_2h_line",
            "burst_target",
            "cannon_2h_line",
        ):
            peak = 3.75 if stock else 3.25
            release = min(tick[-1] - event - 1, 13 if stock else 9)
            amplitude = 1.12 if stock else 0.48
            if r["stem"] in (
                "cannon_2h_arc",
                "cannon_2h_cone",
                "rocket_launcher_2h_line",
            ):
                amplitude = 1.52
            pitch -= amplitude * (ease(x, 0, peak) - ease(x, peak, release))
    return pitch, yaw


def revise(s, k, r):
    q = s.read(k)
    t = np.arange(len(q["time"])) / 4
    event = (
        standing()[k] if r["mode"] == "attack" else s.clips[k]["extras"]["events30"][0]
    )
    prefix = s.routes[k]["tick"]
    pitch, yaw = angles(r, t, event, prefix)
    active = (pitch != 0) | (yaw != 0)
    assert (
        active.any()
        and not active[: prefix * 4 + 1].any()
        and not active[event * 4]
        and not active[-1]
    ), k

    # Rotate about the actual spine root. The rig, both occupied hands and
    # their rigid parts take one world-space transform. No new IK or hand flip.
    H = matrix(q["Root"]) @ matrix(q["Hips"])
    v = s.b["Hips"][:3, :3].T @ (s.b["Spine"][:3, 3] - s.b["Hips"][:3, 3])
    pivot = q["hip"] + H @ v
    # Check both hands at playing speed. Keep the inherited trajectory if a
    # secondary lean would introduce a sharp one-tick counter-motion.
    W = world(q, s.b)
    P = np.stack([W[key + "Hand"][1][::4] for key in ("Left", "Right")])

    def response(p):
        speed = 30 * np.diff(p - q["hip"][::4], axis=1)
        flip = np.sum(speed[:, 1:] * speed[:, :-1], axis=-1) < -0.04
        peak = np.linalg.norm(np.diff(speed, n=2, axis=1), axis=-1).max(axis=1)
        return flip, peak

    inherited, baseline = response(P)
    for gain in (1.0, 0.72, 0.45, 0.25, 0.12, 0.05, 0.02, 0.0):
        A = Rotation.from_euler(
            "YX", np.c_[yaw, pitch] * gain, degrees=True
        ).as_matrix()
        trial = ((P - pivot[::4])[:, :, None, :] @ tr(A[::4]))[:, :, 0, :] + pivot[::4]
        flip, peak = response(trial)
        if not np.any(flip & ~inherited) and np.all(peak <= 1.095 * baseline):
            break
    S = q["Spine"][active]
    rot = tr(H[active]) @ A[active] @ H[active] @ matrix(S)
    target = Rotation.from_matrix(rot).as_quat()
    q["Spine"][active] = np.where((target * S).sum(1)[:, None] < 0, -target, target)

    # Preserve the exact original prefix, release, flight and untouched keys,
    # including quaternion sign. The bow uses a separate 30 Hz track.
    track = s.track(k)
    if isinstance(track, list):
        before = [row.copy() for row in track]
        mount(track, A, pivot - mv(A, pivot))
        for i in np.flatnonzero(~active[::4]):
            track[i] = before[i]
    else:
        paths = [
            (z, key, z[key])
            for z in (track, *track.get("parts", {}).values())
            for key in ("pose", "nodes")
            if key in z
        ]
        mount(track, A, pivot - mv(A, pivot))
        for z, key, old in paths:
            assert len(old) == len(active), (k, key, len(old), len(active))
            for i in np.flatnonzero(~active):
                z[key][i] = old[i]
    s.put(k, q)
    return event, A, pivot


def apply(s):
    for k, r in s.menu.items():
        if owns(r) and k.startswith("chr_atk_"):
            revise(s, k, r)
