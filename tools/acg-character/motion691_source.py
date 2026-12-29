"""Manual outline measurements on the original, checksum-pinned Nintendo study."""

from pathlib import Path
import csv
import json
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion691"
URL = "https://zelda.nintendo.com/skyward-sword-hd/assets/videos/gameplay/button-control.mp4"
SHA = "164a0cefbf7fa140e7a901025431eab236918033d3c258c8df10f7ce7d1ee802"
# Coordinates on 566 x 318. Sleeve root, outer elbow bend and glove band.
# Facing changes across the occlusion. The sword identifies the active arm.
# fmt: off
OBS=[
(128,'ready',(279,166),(287,190),(290,199),(228,196),(308,183),6,'rear. low blade and compressed glove'),
(140,'ready',(279,166),(287,190),(290,199),(228,195),(304,185),6,'rear. guard on screen left'),
(141,'opening',(281,166),(296,191),(304,198),(229,194),(356,182),6,'weapon opens to screen right'),
(142,'windup',(291,173),(308,188),(320,179),(247,157),(365,190),6,'bright forearm leads into dark glove. base of sword above end'),
(143,'strike',(278,168),(293,175),(295,163),(209,170),(362,161),6,'short forearm and bright outer elbow cap. horizontal blade reaches post'),
(144,'occlusion',None,None,None,(215,187),None,9,'head and shield obscure the sword limb. first horizontal division'),
(145,'emerge',None,None,(219,171),(248,193),None,8,'sword visible on screen left. torso hides shoulder'),
(146,'follow',(235,178),(222,184),(205,175),(278,190),None,7,'torso turned. foreshortened limb under blade'),
(147,'follow',(238,179),(222,185),(212,177),(281,192),None,7,'sword extends towards screen left. shield on right'),
(149,'brake',(241,180),(227,186),(218,179),(289,194),None,8,'camera follows post and trunk. elbow bend weak'),
(152,'brake',None,(229,186),(221,180),(286,197),None,9,'cap and flyaway obscure shoulder'),
(156,'return',None,(240,184),(225,181),(275,206),None,9,'withdrawal. foreshortened forearm')
]
# fmt: on
def write():
    OUT.mkdir(exist_ok=True)
    assert (
        json.loads((OUT.parent / "motion649/source.json").read_bytes())["post167"]
        == SHA
    )
    with (OUT / "observations.csv").open("w", newline="", encoding="utf8") as stream:
        writer = csv.writer(stream)
        writer.writerow(
            [
                "f30",
                "phase",
                "sword_shoulder",
                "sword_elbow",
                "sword_wrist",
                "shield_region",
                "blade_tip",
                "outline_error_px",
                "visibility",
                "url",
            ]
        )
        for f, phase, s, e, w, g, p, r, note in OBS:
            writer.writerow(
                [
                    f,
                    phase,
                    *[" ".join(map(str, v)) if v else "" for v in (s, e, w, g, p)],
                    r,
                    note,
                    URL,
                ]
            )
    chains = {f: np.stack((s, e, w)) for f, _, s, e, w, *_ in OBS if all((s, e, w))}
    assert (
        len(chains) == 8
        and chains[142][2, 1] > chains[143][2, 1]
        and chains[143][2, 0] > chains[147][2, 0]
    )
    return chains


if __name__ == "__main__":
    write()
