"""Final residual pass on the event-aligned 824D room."""

import struct
from motion824_trim import pack_room, HOME, base, m, c, read, write
from motion824_balance import apply


def bake(s):
    binary = bytearray(s.raw[28 + struct.unpack_from("<I", s.raw, 12)[0] :])
    changes = read(HOME / "824d" / "changes.json")
    out = HOME / "824e"
    revised = {}
    for k, q in apply(s).items():
        edits = base.append(s, k, q, binary)
        if edits:
            revised[k] = edits
            changes[k] = sorted(set(changes.get(k, []) + edits))
    write(out / "balance.json", revised)
    write(out / "changes.json", changes)
    return c.prune(m.encode(s.d, binary), out / "prune.json", count=len(s.clips))


if __name__ == "__main__":
    pack_room(
        "824d",
        "824e",
        19719,
        19718,
        "dbf188d012401083ecbd5fb412658e6116979197cc06d198e8dd1027a248258e",
        bake,
    )
