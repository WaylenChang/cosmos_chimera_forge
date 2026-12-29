"""Dual-wield attack readings. Numeric annotations only, no game assets."""

import hashlib
import json
import csv
import subprocess
import numpy as np
from motion590_prop import h, SRC, read

OUT = h.BASE / "motion607"
STEMS = ("melee_front", "melee_sweep", "dash")
URL = "https://img.gamewith.jp/common_movies/"
SOURCES = [
    "13cee1807ebbad7a7de9a9f0b911d520",
    "646527deef3bab2757f7d4fe411b3d63",
    "1b0ca44385f0be47413f00326e69607c",
    "d615e473f57226034fa4f931a785033a",
]
# fmt: off
# Annotations from visible projections. Grip A/B designate projected clusters, not assumed handedness across occlusion.
LABEL="head belt gripA gripB blade_endpoint footA footB".split()
VIEWS=[
((181,80,205,195,235,224),{
21:((118,63),(116,117),(95,108),(136,117),(94,126),(103,174),(129,189)),
24:((118,63),(116,117),(94,107),(134,117),(91,126),(102,176),(127,188)),
27:((115,76),(117,124),(146,81),(100,112),(176,70),(100,189),(132,165)),
30:((116,76),(118,120),None,(120,124),None,(107,196),(133,165)),
33:((112,78),(115,124),(103,100),(116,123),(145,144),(108,196),(131,164)),
36:((112,78),(116,124),(103,100),(115,123),(146,146),(108,196),(130,164)),
39:((111,75),(115,120),(99,91),(111,110),(137,143),(104,191),(135,166)),
42:((122,95),(112,131),(80,108),(129,120),(67,110),(100,159),(139,191)),
45:((116,73),(111,118),(100,75),(127,105),None,(102,165),(116,188)),
48:((109,77),(112,116),(91,78),(98,86),None,None,(104,192)),
51:((108,76),(119,121),(87,72),(101,66),None,(128,161),(104,191)),
54:((114,109),(111,138),(93,116),(130,104),None,(126,166),(105,199)),
57:((116,106),(112,137),(89,115),(128,103),None,(128,162),(105,200)),
60:((110,102),(119,134),None,(145,110),None,(137,164),(109,192)),
63:((119,61),(110,112),(92,67),(110,112),None,(134,166),(117,150)),
66:((121,65),(124,109),(104,62),(117,106),(138,87),None,(121,158)),
93:((102,86),(114,121),None,None,None,(108,180),None),
96:((102,90),(114,127),None,(134,110),None,(96,175),None),
99:((121,88),(117,128),(98,101),(133,107),(44,119),(101,177),(150,156)),
102:((107,122),(102,142),None,None,None,None,None),
105:((125,123),(99,140),(91,112),(144,152),None,(95,185),None),
108:((134,118),(103,140),(85,102),(154,132),None,(96,178),None),
111:((135,114),(104,140),(81,99),(154,127),None,(96,179),None),
117:((135,113),(104,139),(81,101),(150,126),(181,142),(96,178),None),
123:((134,100),(108,132),(81,105),(154,118),(170,103),(106,179),None),
129:((127,75),(112,126),(91,104),(151,94),None,(113,180),(126,177))
}),((154,65,215,215,210,210),{
24:((128,70),(126,118),(107,109),(144,114),(112,128),(114,164),(138,178)),
28:((129,70),(127,118),(106,109),(144,114),(111,128),(114,164),(138,178)),
32:((123,79),(124,120),(151,83),(110,110),(173,73),(110,179),(145,154)),
36:((122,80),(121,122),(113,98),(127,123),(142,148),(118,190),(128,155)),
40:((121,79),(122,122),(112,98),(126,123),(144,143),(118,190),(129,155)),
44:((124,69),(123,110),(141,85),(112,109),None,(116,169),(127,165)),
48:((125,87),(124,122),(155,96),(121,118),(179,101),(109,163),(135,177)),
52:((123,85),(136,117),None,None,None,(106,155),(154,163)),
56:(None,(126,122),None,None,None,(107,163),(142,152)),
60:((143,109),(122,132),(97,119),(138,120),(75,130),(102,164),(140,158)),
68:((145,108),(122,131),(97,119),(138,119),(74,131),(100,164),(139,159)),
76:((142,108),(120,130),(96,119),(136,119),(74,130),(99,164),(139,159))
}),((154,65,215,215,210,210),{
4:((127,72),(128,110),(117,103),(145,98),None,(119,150),(139,142)),
8:((130,83),(121,113),None,None,None,(101,155),(141,141)),
16:((112,85),(107,118),(100,97),None,(64,111),(82,157),(131,143)),
24:((105,82),(100,116),(90,97),None,(66,107),(70,157),(123,145))
}),((164,130,203,188,181,168),{
5:((104,73),(102,95),(83,96),(122,108),(101,124),None,None),
10:((93,72),(106,97),(79,77),None,(127,65),None,None),
15:((99,84),(99,102),None,(116,99),None,None,None),
20:((99,78),(104,98),(79,91),None,(62,93),None,None),
25:((111,82),(104,100),(93,111),(122,114),(149,127),None,None),
30:((110,80),(103,100),(86,111),(121,107),(122,139),None,None),
35:((103,77),(97,99),(78,109),None,None,None,None)
})]
USES={
("melee_front","l"):[(0,21,36),(2,4,24)],
("melee_front","r"):[(0,36,51),(1,28,40),(2,4,24)],
("melee_sweep","l"):[(1,40,68),(3,5,20)],
("melee_sweep","r"):[(0,39,60),(3,20,35)],
("dash","l"):[(0,93,129),(1,48,76)],
("dash","r"):[(1,44,76),(0,96,123)]
}
# fmt: on
def run():
    (OUT / "body").mkdir(exist_ok=True, parents=True)
    raw, d, a = read(SRC)
    h.check(hashlib.sha256(raw).hexdigest() == h.MODEL, "428")
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    data = {
        "actor": h.MODEL,
        "catalog": {},
        "events": {},
        "intent": "Manual projected pixels x right y down 566 x 318 30Hz. Uncertainty 10px or 20px in VFX. A and B indicate visible clusters only. No claim of consistent anatomical side or tip identity across occlusion. Source 0,1 open field facing forward away from camera changing to screen right during low push. Source 2 giant target ahead screen right, feet separate at contact. Source 3 facing target ahead and above, opposite cutting arcs in successive beats.",
        "sources": [],
    }
    digest = OUT / "hashes.json"
    hashes = json.loads(digest.read_bytes()) if digest.exists() else {}
    for i, ((x, y, w, hgt, sw, sh), frames) in enumerate(VIEWS):
        url = URL + SOURCES[i] + ".mp4"
        if url not in hashes:
            z = subprocess.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    url,
                    "-an",
                    "-t",
                    str((max(frames) + 2) / 30),
                    "-vf",
                    "fps=30,scale=566:318",
                    "-pix_fmt",
                    "rgb24",
                    "-f",
                    "rawvideo",
                    "-",
                ],
                check=True,
                stdout=subprocess.PIPE,
            )
            stride = 566 * 318 * 3
            h.check(len(z.stdout) >= stride * (max(frames) + 1), "Frames")
            hashes[url] = {
                str(k): hashlib.sha256(
                    z.stdout[k * stride : (k + 1) * stride]
                ).hexdigest()
                for k in frames
            }
        data["sources"].append(
            dict(
                url=url,
                observations=[
                    dict(
                        frame=k,
                        time=k / 30,
                        points={
                            key: [
                                round(x + p[0] * w / sw, 1),
                                round(y + p[1] * hgt / sh, 1),
                            ]
                            for key, p in zip(LABEL, pts, strict=True)
                            if p
                        },
                        sha256=hashes[url][str(k)],
                    )
                    for k, pts in frames.items()
                ],
            )
        )
    digest.write_text(json.dumps(hashes, indent=1))
    rows = []
    for (stem, side), uses in USES.items():
        clip = f"chr_atk_{stem}_{side}"
        (r,) = [
            r
            for s in spec
            if s["grip_mode"] == "dual_wield"
            for r in s["clips"]
            if "chr_" + r["action_id"] == clip
        ]
        (anim,) = [s for s in d["animations"] if s["name"] == clip]
        n, hit, end = [(22, 9, 16), (25, 11, 19), (24, 10, 18)][STEMS.index(stem)]
        h.check(
            r["frames"] == n
            and r["hand"] == dict(l="left", r="right")[side]
            and r["root_motion"] == (stem == "dash")
            and not r["loop"]
            and not any(
                a(s["input"]).size != n
                or not np.allclose(a(s["input"]).ravel(), np.arange(n) / 30, atol=1e-6)
                for s in anim["samplers"]
            ),
            clip,
        )
        h.check(
            [(s["name"], s["frame"]) for s in r["events"]]
            == [("ev_hit", hit), ("ev_end_lock", end)],
            clip,
        )
        h.check("Socket_Hand" + side.upper() + "_Prop" in r["active_sockets"], "Socket")
        data["catalog"][clip] = r
        data["events"][clip] = uses
        rows.append(
            dict(
                clip=clip,
                keys=n,
                hit=hit,
                unlock=end,
                moving=r["root_motion"],
                hand=r["hand"],
                windows=uses,
                observed=[
                    "alternating cross cuts and foot spread",
                    "broad arc and rotation",
                    "low forward step and trailing blade",
                ][STEMS.index(stem)],
                designed="active side, depth, fingers"
                + (", axial thrust" if stem == "dash" else ""),
            )
        )
    (OUT / "landmarks.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8"
    )
    with (OUT / "matrix.csv").open("w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":
    run()
