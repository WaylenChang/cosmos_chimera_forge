"""Sequence the release, strike and loaded pickup on the 826C trajectories."""

import os

os.environ["ROOM826"] = "826c"
import motion826_stage as base
from motion826_arc import path_between
from motion822_body import read_pose, world, mv, tr, matrix
from motion825_arc import UP
from motion821_arms import rotation
from motion822_solve import quat
from motion824_clock import _sample
from motion827_step import legs, pulse
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=1)
def plans():
    return base.read(base.OUT / "changes.json")


def timing(t, plan, last, k):
    # Redistribute the time before the strike without moving its marker.
    # Ease through the high point, then accelerate into the last two ticks.
    heavy = plan["held"] in ("hammer", "axe")
    release = 0.46 if plan["right"] else 0.38
    if k == "chr_atk_scythe_sweep":
        release = 0.32
    width = np.where(t < 0, 4.8 if plan["right"] else 3.9, 3.9)
    if "_roll_" in k:
        width = 3.9
    if k.endswith("_dash"):
        width = 3.45
    if k in ("chr_atk_staff_2h_dash", "chr_atk_banner_2h_dash"):
        width = 2.3
        release = 0.24
    if plan["held"] == "scythe" and plan["right"]:
        width = np.where(t < 0, 4.3, 0.95)
    a = t * release * np.exp(-((t / width) ** 2)) * pulse(t, -11, -8, 3, 7)
    # Let the head settle for two to three ticks as the user takes the load.
    # The slow part belongs to the start of the pickup, not to the strike.
    x = t - plan["land"]
    delay = 2.15 if heavy else 1.95
    recover = 6
    if k.endswith("_sweep_l") and heavy:
        delay = 2
        recover = 14.5
    if k == "chr_atk_staff_2h_sweep_l":
        delay = 2
    if k.endswith("_roll_right") and heavy:
        delay = 1.65
    if k == "chr_atk_banner_2h_roll_left":
        delay = 2.25
    b = delay * pulse(x, -0.35, 5.5, recover, last - plan["land"] - 1.75)
    grid = t + a - b
    assert np.all(np.diff(grid) > 0)
    return grid


def sweep(s, k):
    plan = plans()[k]["plan"].copy()
    old = read_pose(s, k)
    event = plan["event"]
    t = old["time"] * 30 - event
    warped = timing(t, plan, t[-1], k)
    grid = np.arange(len(t)) + 4 * (warped - t)
    src = np.asarray(s.track(k)["pose"])
    rate = (len(src) - 1) // (len(t) - 1)
    p = src[::rate]
    o = _sample(p[:, :3], grid)
    M = matrix(_sample(p[:, 3:], grid, True))
    q = {
        n: x.copy()
        if n in ("time", "root", "Root")
        else _sample(x, grid, x.shape[1] == 4)
        for n, x in old.items()
    }
    W = world(q, s.b)
    G, shift = legs(q, W, t, k, plan)
    # Carry the tool in an unbroken rising arc. The arms rise while
    # the body turns away, with the hands trailing until the final cast.
    roll = "_roll_" in k
    jump = "_jump_" in k
    start = plan["start"]
    if plan["right"]:
        yaw = (4 if jump or roll else 7) * pulse(t, start, start + 6, -9.5, -3.1)
    elif k.endswith("_sweep") and plan["held"] not in ("axe", "hammer"):
        yaw = -11 * pulse(t, -27, -17, -16, -7)
    elif k.endswith("_dash"):
        yaw = 0 * t
    else:
        yaw = -8 * pulse(t, max(start, -16), -9, -8.8, -3.2)
    D = rotation(UP, np.radians(yaw))
    q["Spine"] = quat(tr(G) @ D @ W["Spine"][0])
    pivot = W["Spine"][1]
    o = pivot + shift + mv(D, o - pivot)
    R = D @ M
    first = max(s.routes[k]["tick"] - event, -21 if roll else start)
    active = (t > first) & (t < t[-1] - 1)
    for n in q:
        q[n][~active] = old[n][~active]
    path = path_between(np.c_[o, quat(R)], src, active)
    return q, path, plan, warped
