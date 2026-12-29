"""Finish two spear rolls and the axe jump on the already synchronized 824E grid."""

from motion824_trim import (
    pack_room,
    HOME,
    c,
    base,
    read,
    write,
    m,
    read_pose,
    check,
    world,
    shared,
)
from motion824_balance import balance
from motion824_clock import retime
from unittest.mock import patch
import struct


def bake(s):
    out = HOME / "824g"
    changes = read(out.parent / "824e" / "changes.json")
    clocks = read(out / "clock.json")
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    travel = "chr_adv_spear_2h_roll_right"
    attack = "chr_atk_spear_2h_roll_right"
    prior = None
    for k in (travel, attack):
        q = read_pose(s, k)
        route = s.routes.get(k)
        if route:
            shared(q, prior, route)
        for _ in range(2):
            balance(q, world(q, s.b), "Left", route["tick"] if route else -1, 120)
        if route:
            shared(q, prior, route)
        else:
            prior = q
        assert check(q, s.b)["motion"]["native"] < 18
        changes[k] = sorted(set(changes[k] + base.append(s, k, q, binary)))
    k = "chr_atk_axe_2h_jump_backward"
    extra = retime(
        s,
        k,
        read_pose(s, k),
        binary,
        # Minimize local arm acceleration on the 824E jump with both palm
        # frames locked to the axe. The seven coefficients are source ticks.
        dict(
            drive=0,
            brake=0,
            airborne=[
                0.03164,
                -0.03266,
                -0.08745,
                0.06694,
                0.14264,
                -0.05550,
                -0.08760,
            ],
        ),
    )
    assert extra["cut"] + 1 <= 21 and extra["events"] == [36]
    clocks[k]["airborne"] = extra
    changes[k] = sorted(set(changes[k] + extra["changes"]))
    write(out / "clock.json", clocks)
    write(out / "changes.json", changes)
    s.edits[k] = True
    with patch.object(c, "connect", lambda js: js):
        js = s.player()
    return c.prune(m.encode(s.d, binary), out / "prune.json", count=len(s.clips)), js


if __name__ == "__main__":
    pack_room(
        "824e",
        "824g",
        19721,
        19719,
        "4f3df2056b0b68e4e3dbdf6cd7e325e78069428b55065e7ba57dd58e2863f678",
        bake,
    )
