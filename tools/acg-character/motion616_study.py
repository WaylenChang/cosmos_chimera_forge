"""Screen observations for two existing 428 weapon state changes."""

from hashlib import sha256
import json
import subprocess
import numpy as np
from motion590_prop import SRC, h, read

OUT = h.BASE / "motion616"
DRAW = "chr_weapon_draw"
STOW = "chr_weapon_sheathe"
# fmt: off
VIEWS={
DRAW:("cfbbcc28d5ef417257055f2a5dfcf0f8",[195,106,170,149,183,160],"Facing screen left, no visible enemy. Static hands at side. Lead foot plants left. A blade appears across waist then sweeps right during attack. No evidence of a rigid physical sheath or finger opening. End before vertical hit.",{
0:((92,40),(94,86),(84,89),None,None,(85,134),(98,129)),
6:((96,41),(94,86),(88,89),None,None,(87,135),(101,130)),
7:((79,43),(86,83),(91,71),None,None,(87,126),(99,138)),
8:((79,45),(88,80),(90,72),None,(140,98),(85,126),(105,136)),
9:((79,49),(83,83),(66,70),(78,73),(124,72),(78,126),(116,139)),
10:((72,57),(88,86),(111,61),(86,85),(140,44),(78,124),(125,138)),
12:((74,58),(89,87),(117,57),(86,87),(154,45),(78,124),(126,138)),
14:((74,58),(89,87),(120,58),(86,87),(150,48),(78,124),(126,138)),
16:((92,43),(88,86),(68,86),None,(17,120),(73,122),(127,140)),
18:((86,43),(92,80),(59,39),(114,61),None,(71,123),(120,141))
}),
STOW:("6039bd4df99833628ce10ab283c75fa4",[206,112,156,141,206,186],"Facing screen left, no visible enemy. Wide planted legs. Glow at belt. Rearward dark blade line pivots to horizontal as legs close. Luminous effect hides actual insertion. Use torso and belt approach plus release. Exclude disappearance.",{
40:((72,70),(87,110),(79,88),(98,86),(141,100),(72,142),(132,170)),
44:((72,70),(87,110),(79,88),(98,86),(141,100),(72,142),(132,170)),
46:((77,70),(89,110),None,None,None,(73,142),(133,170)),
50:((75,70),(91,110),(84,90),None,(148,100),(74,142),(133,170)),
54:((75,71),(91,112),(90,99),(108,99),(150,111),(77,146),(129,169)),
56:((75,71),(91,112),(90,99),(108,99),(154,115),(77,146),(129,169)),
58:((74,71),(91,112),(90,99),(108,99),(154,115),(77,146),(129,169)),
60:((79,69),(96,110),(90,98),(112,101),(164,106),(92,147),(117,161)),
62:((79,67),(95,104),(84,101),(100,104),(160,102),(96,151),(108,162)),
64:((85,55),(101,101),(77,94),(107,103),None,(94,151),(102,158)),
66:((86,55),(100,103),None,(105,104),None,(93,155),(107,152))
})}
# fmt: on
def run():
    (OUT / "body").mkdir(exist_ok=True, parents=True)
    raw, d, a = read(SRC)
    h.check(sha256(raw).hexdigest() == h.MODEL, "428")
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    data = dict(
        actor=h.MODEL,
        catalog={},
        events={},
        method="Manual screen projection, xy right/down, 566x318, 30 Hz. Uncertainty 8 to 18 pixels. Grip A/B are visible wrist clusters without confirmed handedness across bright effects. No finger data.",
    )
    cache = OUT / "hashes.json"
    hashes = json.loads(cache.read_bytes()) if cache.exists() else {}
    for clip, (code, (x, y, w, ht, sw, sh), desc, frames) in VIEWS.items():
        url = f"https://img.gamewith.jp/common_movies/{code}.mp4"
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
                str(k): sha256(z.stdout[k * stride : (k + 1) * stride]).hexdigest()
                for k in frames
            }
        (r,) = [
            r
            for s in spec
            if s["grip_mode"] == "dual_wield"
            for r in s["clips"]
            if "chr_" + r["action_id"] == clip
        ]
        (anim,) = [s for s in d["animations"] if s["name"] == clip]
        h.check(
            r["frames"] == 18
            and r["hand"] == "right"
            and not r["root_motion"]
            and not r["loop"]
            and not any(
                a(s["input"]).size != 18
                or not np.allclose(a(s["input"]).ravel(), np.arange(18) / 30, atol=1e-6)
                for s in anim["samplers"]
            ),
            clip,
        )
        h.check(
            [(s["name"], s["frame"]) for s in r["events"]]
            == ([("ev_spawn_fx", 6)] if clip == DRAW else []),
            clip,
        )
        h.check(
            r["active_sockets"] == ["Socket_HandR_Prop", "Socket_Hands_Armor"], "Socket"
        )
        data["catalog"][clip] = r
        data["events"][clip] = dict(
            url=url,
            description=desc,
            observations=[
                dict(
                    frame=k,
                    time=k / 30,
                    points={
                        key: [round(x + p[0] * w / sw, 1), round(y + p[1] * ht / sh, 1)]
                        for key, p in zip(
                            "head belt gripA gripB line_endpoint footA footB".split(),
                            pts,
                            strict=True,
                        )
                        if p
                    },
                    sha256=hashes[url][str(k)],
                )
                for k, pts in frames.items()
            ],
        )
    cache.write_text(json.dumps(hashes, indent=1))
    (OUT / "landmarks.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8"
    )


if __name__ == "__main__":
    run()
