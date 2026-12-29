"""Measured joint / prop centres and checksums from silent video samples."""

import json
from pathlib import Path
from motion429_hands import BASE, MODEL, check

OUT = BASE / "motion578"
P = "chr_wpn_spear_2h_block"
S = "chr_atk_sword_shield_guard_sweep"
# Hand readings in crop coordinates, converted to original sample space below.
# fmt: off
STUDIES=[
(P,"Elden Ring, spear demonstration","aIDj9VnsEJs",952,[130,78,306,240,252,198],
"Side view to the right, no opponent. Near arm rises, legs separate, shaft foreshortens as it comes up. The far wrist overlaps the near wrist. Projection cannot resolve depths.",
"head waist near_elbow near_wrist far_elbow far_wrist near_knee far_knee near_ankle far_ankle",
{
28612:("rest",(128,50),(124,103),(111,93),(131,112),(146,86),(163,78),(115,145),(142,133),(112,183),(137,167)),
28617:("raise",(133,58),(128,104),(122,87),(150,91),(148,87),(163,78),(122,147),(142,135),(112,184),(138,164)),
28620:("brace",(132,57),(125,108),(146,80),(164,78),(144,92),(160,82),(123,151),(149,133),(97,186),(144,165)),
28623:("brace",(133,57),(124,109),(144,78),(166,75),(144,92),(160,82),(122,152),(150,136),(95,186),(145,166)),
28631:("hold",(135,58),(124,109),(144,76),(166,73),(144,92),(160,80),(122,152),(151,136),(95,186),(145,166)),
28646:("hold",(135,58),(124,109),(144,76),(166,73),(144,92),(160,80),(122,152),(151,136),(95,186),(145,166)),
28654:("release",(128,61),(119,110),(111,91),(134,88),(145,89),(162,77),(122,151),(147,137),(95,186),(145,166)),
28661:("rest",(131,58),(126,110),(111,92),(127,109),(144,90),(160,79),(120,147),(141,136),(106,180),(139,166))}),
(P,"Elden Ring, rear repetition","aIDj9VnsEJs",952,[130,78,306,240,252,198],
"Separate rear view, target into the screen. Tip to actor left, butt to actor right. Right elbow spreads outward. Wrist proxies on shaft. Left grip hidden by shoulder. Do not triangulate separate takes.",
"head waist left_elbow right_elbow right_wrist left_ankle right_ankle point butt",
{
28812:("rest",(126,49),(126,102),(112,87),(146,89),(153,103),(106,174),(146,180),(87,23),(164,120)),
28817:("rest",(126,49),(126,102),(112,87),(146,89),(153,103),(106,174),(146,180),(87,23),(164,120)),
28819:("raise",(126,53),(126,104),(104,88),(146,85),(159,91),(106,174),(149,180),(70,49),(190,108)),
28821:("raise",(126,56),(126,107),(106,91),(155,76),(166,73),(106,174),(149,185),(40,81),(191,71)),
28825:("brace",(126,58),(126,111),(106,91),(155,74),(169,70),(106,174),(149,186),(36,87),(188,65)),
28832:("hold",(126,58),(126,111),(106,91),(155,74),(169,70),(106,174),(149,186),(36,87),(188,65)),
28844:("hold",(126,58),(126,111),(106,91),(155,74),(169,70),(106,174),(149,186),(36,87),(188,65)),
28853:("hold",(126,58),(126,111),(106,91),(155,74),(169,70),(106,174),(149,186),(36,87),(188,65)),
28855:("hold",(126,58),(126,111),(106,91),(155,74),(169,70),(106,174),(149,186),(36,87),(188,65)),
28857:("release",(126,58),(126,111),(106,91),(155,79),(169,77),(106,174),(149,186),(49,54),(188,81)),
28861:("release",(128,59),(124,107),(107,87),(149,93),(160,95),(106,174),(145,182),(83,32),(180,108)),
28866:("rest",(126,49),(126,102),(112,87),(146,89),(153,103),(106,174),(146,180),(87,23),(164,120))}),
(S,"Monster Hunter Wilds, guard slash","7t-Abzep57g",405,[179,128,208,186,235,210],
"Elevated rear oblique view looking at open training space. Sword on actor left, shield right. The shield stays high during the cut. Broad sweep crosses from screen left to right. No struck target. Subtitles cut off the feet. The designed adaptation reverses hands and keeps an independent shield aim.",
"head waist sword_elbow sword_wrist blade_end shield_center near_knee",
{
12177:("entry",(98,54),(101,120),(88,91),(72,108),(43,72),(117,66),(81,139)),
12180:("brace",(100,66),(106,119),(87,106),(72,119),(55,82),(87,70),(79,136)),
12183:("brace",(91,64),(100,119),(84,104),(76,119),(63,78),(104,83),(78,135)),
12186:("brace",(89,62),(99,119),(86,101),(76,119),(65,74),(106,79),(78,135)),
12189:("load",(88,57),(103,118),(84,90),(67,94),(61,35),(110,66),(78,136)),
12192:("cut",(108,55),(111,117),(98,67),(90,55),(31,53),(122,56),(83,140)),
12195:("cross",(113,55),(107,111),(119,73),(141,84),(195,90),(130,56),(86,138)),
12198:("follow",(119,63),(113,113),None,None,None,(138,65),(89,142)),
12201:("return",(117,62),(111,107),(86,76),None,(164,88),(129,67),(84,133)),
12204:("return",(103,62),(100,114),(79,79),(70,87),None,(114,75),(80,134)),
12207:("settle",(99,68),(98,119),(90,104),(84,117),(72,82),(116,83),(79,138)),
12213:("rest",(101,60),(100,119),(89,103),(79,122),(35,76),(115,82),(78,138))}),
(S,"Monster Hunter Wilds, cut detail","7t-Abzep57g",406,[179,128,208,186,274,245],
"Overlapping cut samples from same take. Bright trail at f12194 is excluded from point estimates. Blade passes across the projected body while the shield stays beside the head.",
"head waist sword_elbow sword_wrist blade_end shield_center",
{
12190:("load",(110,65),(123,137),(94,111),(69,102),(114,26),(133,78)),
12191:("lift",(113,62),(124,135),(91,96),(78,71),None,(128,69)),
12192:("cut",(123,61),(126,135),(110,80),(105,62),(34,60),(144,69)),
12193:("cut",(130,59),(127,132),None,None,None,(146,62)),
12194:("cross",(136,59),(125,130),(142,87),(170,86),None,(151,60)),
12195:("cross",(132,62),(124,131),(139,86),(166,94),(221,100),(151,65)),
12196:("follow",(130,62),(123,130),None,None,None,(151,70))})]
# fmt: on


def run():
    specs = json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "Data/character-anims/character-anims.json"
        ).read_bytes()
    )
    catalog = {
        "chr_" + c["action_id"]: c
        for spec in specs
        for c in spec["clips"]
        if ("chr_" + c["action_id"], spec["grip_mode"])
        in [(P, "two_handed"), (S, "one_hand_shield")]
    }
    check(catalog[P]["frames"] == 30 and not catalog[P]["events"], "Spear contract")
    check(
        catalog[S]["frames"] == 26
        and catalog[S]["events"] == [{"name": "ev_hit", "frame": 12, "time_ms": 400}],
        "Shield contract",
    )
    check(
        all(
            r["hand"] == "both" and not r["loop"] and not r["root_motion"]
            for r in catalog.values()
        ),
        "Action",
    )
    data = dict(
        actor_sha256=MODEL,
        catalog=catalog,
        events={P: [], S: []},
        method="Visual joint estimates at 30 Hz, 566x318, x right y down. Allow 10px on bare joints and 18px under armour. Omit hidden points. Finger and wrist rotations unknown. No 3D tracking.",
    )
    hashes = json.loads((OUT / "hashes.json").read_bytes())
    for clip, title, code, start, crop, description, labels, marks in STUDIES:
        x, y, w, h, sw, sh = crop
        rows = []
        for i, (phase, *pts) in marks.items():
            points = {
                key: [round(x + p[0] * w / sw, 1), round(y + p[1] * h / sh, 1)]
                for key, p in zip(labels.split(), pts, strict=True)
                if p is not None
            }
            rows.append(
                dict(
                    frame=i,
                    seconds=round(i / 30, 4),
                    phase=phase,
                    points=points,
                    rgb_sha256=hashes[code + str(start)][str(i)],
                )
            )
        data["events"][clip].append(
            dict(
                title=title,
                url="https://www.youtube.com/watch?v="
                + code
                + "&t="
                + str(start)
                + "s",
                observations=rows,
                notes=description,
            )
        )
    (OUT / "landmarks.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8"
    )


if __name__ == "__main__":
    run()
