"""Sparse observations on the two priority motions. Advance every tick."""

import json
import sys
from probe416 import evaluate
import stage419 as stage


def inspect(folder):
    print(folder.name)
    for clip in json.loads((folder / "result.json").read_bytes()):
        print(clip["name"], "step arm leg sleeveFlags path area minW maxW skirtFlags")
        for r in clip["rows"]:
            print(
                round(r["t"] * 30),
                sum(map(len, r["hits"])),
                sum(len(h) for k, h in r["thighs"]),
                sum(w["opposed"] + w["reversed"] for w in r["walls"]),
                *(
                    round(v, 2)
                    for v in [
                        max(x[1] for x in r["panels"]),
                        min(x[2] for x in r["strain"]),
                        min(x[0] for x in r["strain"]),
                        max(x[1] for x in r["strain"]),
                    ]
                ),
                sum(v[4] + v[5] for v in r["pieces"].values()),
            )


if __name__ == "__main__":
    if not sys.argv[1:]:
        evaluate(
            {
                "chr_getup": [5, 6, 8, 15, 16, 21, 22, 26],
                "chr_atk_axe_1h_dash": [0, 3, 11, 12, 26],
            },
            stage,
            True,
        )
    inspect(stage.ROOM / sys.argv[1] if sys.argv[1:] else max(stage.ROOM.glob("diag*")))
