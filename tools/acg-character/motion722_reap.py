"""Use the original inner cutting edge and contact target in the fitted 428 solve."""

import json
import torch as t
import motion631_body as model
from motion712_melee import elbow_cost, BASE, SRC, MODEL, read, sha256, require


def solve():
    raw, doc, arr = read(SRC / "amemori_sumiha.glb")
    require(sha256(raw).hexdigest() == MODEL, "428")
    k = (
        model.CLIPS[0]
        if isinstance(model.CLIPS, (list, tuple))
        else next(iter(model.CLIPS))
    )
    contact = json.loads((BASE / "motion631/body/events.json").read_bytes())[k][
        "contact"
    ]
    index = contact["index_120"]

    def edge(ctr, M):
        path = ctr + M @ ctr.new_tensor(model.rot("y",90) @ contact["local_m"])
        goal = ctr.new_tensor(contact["point_m"])
        vel = ctr.new_tensor(contact["velocity_m_s"])
        dt = t.arange(-4, 5, dtype=ctr.dtype)[:, None] / 120
        diff = path[index - 4 : index + 5] - goal - vel * dt
        return 240000 * diff.square().sum() + 800000 * diff[4].square().sum()

    def arms(*args):
        return elbow_cost(*args)

    arms.edge = edge
    arms.iterations = 520
    model.OUT = BASE / "motion722/body"
    model.solve(doc, arr, arms)


if __name__ == "__main__":
    solve()
