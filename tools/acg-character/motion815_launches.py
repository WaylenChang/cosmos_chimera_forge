"""Check actual live launches and their local history, independently of average rate."""

from motion815_stage import OUT, STAGE, read, write
from motion812_evidence import timing
from unittest.mock import patch
import re, os
import motion812_evidence as gate
from itertools import groupby


def audit():
    dest = OUT / os.getenv("BATCH815", "timing")
    data = read(dest / "review.json")
    ui = (STAGE / "room.js").read_text("utf8")
    result = {}
    for row in data:
        if "cold" not in row:
            continue
        folder = OUT / row["receipt"]
        name = row["task"]
        raw = read(folder / "data.json")["raw"][:727]
        assert not read(folder / "errors.json")
        with patch.object(gate, "HOME", OUT.parent):
            assert timing(row["tag"], row) == row["screen"]
        actions = [
            (key, len(list(g)))
            for key, g in groupby(
                (x["clip"].removesuffix("_short") for x in raw if x["phase"] == "play")
            )
        ]
        ids = [a[0] for a in actions]
        if name == "walk":
            want = ["chr_adv_sword_2h_walk"]
        else:
            preset = re.search("'" + re.escape(name) + "'\\s*:\\s*'([^']+)'", ui)
            want = ["chr_" + k for k in preset[1].split()]
        first = next(
            (i for i in range(len(ids)) if ids[i : i + len(want)] == want), None
        )
        crossings = {a: b for a, b in actions if a in want}
        result[name] = dict(
            receipt=folder.name,
            expected=want,
            first=first,
            actions=actions,
            passed=first is not None,
        )
        print(name, first, crossings if first is not None else str(actions)[:380])
    write(dest / "launches.json", result)
    assert result and all(x["passed"] for x in result.values())


if __name__ == "__main__":
    audit()
