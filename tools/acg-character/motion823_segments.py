"""Carry the solved loop pose into the surrounding attack segments."""

from scipy.spatial.transform import Rotation
from motion810_blades import matrix, tr, swing
from motion821_arms import ramp
from motion822_solve import quat
from motion822_body import norm, SIDES
from motion823_arms import PARTS, project
from motion823_polish import frames


def sibling(k):
    for family in ("_whirlwind_", "_flurry_"):
        for suffix in ("start", "finish"):
            if family + suffix in k:
                return k.replace(family + suffix, family + "loop"), suffix == "start"
    return None


def join(q, W, loop, opening):
    j, end = (-1, 0) if opening else (0, -1)
    t = q["time"]
    weight = 1 - ramp(abs(t - t[j]) / 0.225)
    for side in SIDES:
        names = [side + n for n in PARTS]
        for name in names:
            M = matrix(q[name])
            delta = Rotation.from_matrix(matrix(loop[name])[end] @ M[j].T).as_rotvec()
            q[name] = quat(
                Rotation.from_rotvec(delta * weight[:, None]).as_matrix() @ M
            )
        V = frames(q, W, side)
        (S, C), (U, A), (L, E), (_, p) = [V[n] for n in names]
        H, P = W[names[-1]]
        length = norm(A - C), norm(E - A), norm(p - E)
        X, Y = A, E
        for _ in range(14):
            X, Y = project(C, X, Y, P, length)
        assert abs(norm(Y - X) - length[1]).max() < 1.0e-7
        S = swing(A - C, X - C) @ S
        U = swing(E - A, Y - X) @ U
        L = swing(p - E, P - Y) @ L
        for n, M, K in zip(names, (W["UpperChest"][0], S, U, L), (S, U, L, H)):
            q[n][weight > 0] = quat(tr(M) @ K)[weight > 0]
