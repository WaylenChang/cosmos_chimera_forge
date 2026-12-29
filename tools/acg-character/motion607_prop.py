"""Two project daggers, one independently fitted to each 428 palm."""

from motion590_prop import geometry as source, spec as grip, hand_pose
import numpy as np


def geometry():
    mesh = source()["dagger"]
    return dict(right=mesh, left=mesh)


def spec(side, inv):
    basis, center, fingers, mount = grip(side, inv)
    if side == "Left":
        center[0] += 0.00045
        palm = np.linalg.inv(mount)
        palm[:3, 3] = center
        mount = np.linalg.inv(palm)
        revised = hand_pose(
            side,
            inv,
            dict(
                Index=(35.25, 51, 47.5),
                Middle=(36.8, 54, 50),
                Ring=(36.2, 51, 47),
                Little=(27.8, 51, 46),
            ),
        )
        fingers.update({k: v for k, v in revised.items() if "Thumb" not in k})
    return basis, center, fingers, mount
