"""Numeric video annotations and verified 428 contracts, no motion tracks read."""

from hashlib import sha256
import csv
import json
import numpy as np
from motion590_prop import h, read, SRC, OUT

IDLE = "chr_wpn_dagger_wand_1h_idle"
B = "chr_wpn_dagger_wand_1h_block"
S = "chr_atk_dagger_wand_1h_sweep"
F = "chr_atk_dagger_wand_1h_front"
W = "chr_atk_dagger_wand_1h_ranged"
ER = "dnWM_0JKWjQ"
# fmt: off
studies=[
(IDLE,ER,0,[125,62,316,250,210,166],"Right profile to front and rear. Blade low along outer thigh. Empty off hand hangs slightly away. View rotates around a stationary subject. No visible enemy.",
"head belt right_elbow right_wrist tip left_wrist right_foot left_foot",{
1:("side",(109,50),(107,96),(93,87),(96,108),(130,116),None,(91,154),(116,141)),
30:("side",(105,50),(103,96),(91,87),(95,108),(127,117),None,(90,154),(114,141)),
60:("side",(105,50),(103,96),(91,87),(95,108),(127,117),None,(90,154),(114,141)),
90:("oblique",(106,51),(104,94),(87,82),(81,104),(81,119),(128,100),(84,152),(124,138)),
130:("front",(107,50),(104,92),(88,80),(81,101),(69,112),(130,102),(87,149),(120,151)),
160:("oblique",(105,51),(104,92),(91,80),(85,98),(63,104),(124,104),(91,144),(117,148)),
190:("far",(101,49),(104,91),None,None,(82,95),(97,104),(115,140),(100,149)),
248:("rear",(103,50),(104,95),(123,82),(132,101),None,(81,99),(130,154),(89,151)),
273:("rear",(105,50),(106,93),(124,82),(130,103),(130,112),(83,98),(128,152),(90,149))}),
(B,ER,508,[124,60,320,256,225,180],"Two hands on one dagger in a stable guard. Armoured wrists overlap. Visible grip cluster at face level, side view faces right then front view faces camera. Position of each supporting digit is unknown. Design uses only the right prop mount and a left palm support.",
"head belt right_elbow left_elbow grip tip right_knee left_knee right_foot left_foot",{
15260:("side_ready",(115,56),(111,103),(117,92),None,(134,92),(143,63),(109,136),(125,131),(96,171),(122,157)),
15280:("side_ready",(115,56),(111,103),(117,92),None,(134,92),(143,63),(109,136),(125,131),(96,171),(122,157)),
15300:("side_guard",(128,77),(113,107),(112,80),(149,101),(143,84),(157,68),(105,141),(140,130),(88,170),(140,156)),
15320:("side_guard",(128,77),(113,107),(112,80),(149,101),(143,84),(157,68),(105,141),(140,130),(88,170),(140,156)),
15340:("release",(115,56),(111,103),(117,92),None,(134,92),(143,63),(109,136),(125,131),(96,171),(122,157)),
15460:("front_ready",(112,55),(113,102),(95,89),(130,87),(110,98),(91,67),(98,129),(125,130),(90,162),(133,168)),
15480:("front_guard",(109,64),(108,111),(78,82),(99,106),(87,90),(119,72),(87,132),(115,136),(84,154),(133,173)),
15500:("front_guard",(109,64),(108,111),(78,82),(99,106),(87,90),(119,72),(87,132),(115,136),(84,154),(133,173)),
15520:("release",(113,55),(113,102),(95,89),(130,87),(110,98),(91,67),(98,129),(125,130),(90,162),(133,168))}),
(S,ER,110,[193,84,333,229,245,168],"One-handed heavy turn, front-right of frame is the open practice direction. Right arm travels across the body. Left arm trails. End before the second attack. Screen travel includes a chase-camera pan, preserve the in-place game contract.",
"head belt right_elbow right_wrist tip left_wrist rear_foot front_foot",{
3300:("coil",(87,61),(75,101),(60,83),(68,96),None,(102,113),(58,154),(94,133)),
3302:("coil",(89,62),(78,102),(58,83),(53,96),(54,65),(108,113),(65,153),(94,137)),
3304:("lift",(92,62),(79,102),(64,80),(50,85),(25,53),(116,103),(67,153),(97,139)),
3306:("open",(115,60),(101,99),(90,72),(72,66),(38,48),(146,103),(59,150),(121,147)),
3308:("turn",(140,60),(135,100),None,(126,60),(107,43),None,(92,153),(161,137)),
3310:("cut",(148,68),(143,110),(165,83),(184,84),(232,71),(126,103),(118,140),(148,151)),
3312:("follow",(137,73),(123,110),None,None,None,(111,99),(103,150),(127,143)),
3316:("settle",(119,75),(106,110),None,None,None,(88,99),(91,145),(118,148))}),
(W,"https://img.gamewith.jp/common_movies/f8a8315addf17da1f8cc84b39777af8c.mp4",0,[88,85,340,233,243,167],"Tears of the Kingdom, gem and magic rod demonstration, https://gamewith.jp/zelda-totk/article/show/400020. Camera behind. Enemy cluster ahead and right. Right hand raises rod, brings the head back and sweeps through a wide ice discharge. A camera zoom, mist and frame edge hide feet, some joints and exact first separation. Use the arm sweep and target line only. The game FX does not identify a discrete projectile.",
"head belt right_elbow right_wrist rod_head threat",{
8:("lift",(83,87),(100,130),(122,91),(128,66),(138,42),(175,15)),
12:("lift",(82,86),(99,130),(122,92),(119,74),(116,55),(170,23)),
16:("load",(90,91),(93,134),(122,96),(124,119),(106,155),(177,24)),
20:("load",(94,94),(93,139),(122,101),(119,121),None,(177,22)),
23:("hold",(94,94),(93,139),(122,101),(119,121),None,(177,22)),
26:("hold",(99,94),(97,140),(132,96),(120,117),(79,159),(177,22)),
27:("start_cast",(106,93),(104,138),(132,100),(136,113),(140,145),(177,23)),
28:("extend",(110,96),(108,142),(141,115),(157,111),(232,106),(177,24)),
29:("extend",(94,102),(101,146),(120,123),(127,114),(185,100),(177,24)),
30:("cross",(82,107),(88,144),None,None,(140,101),(177,24)),
32:("cross",(82,107),(88,144),None,None,None,(177,24)),
33:("mist",(75,109),(86,143),None,None,None,None),
40:("follow",(76,108),(82,144),(65,131),(42,138),None,None),
52:("follow",(72,108),(82,144),(65,131),(48,140),None,(172,42)),
65:("return",(112,104),(108,143),None,None,None,(159,46)),
76:("ready",(113,92),(118,137),(136,123),(143,122),(185,149),(159,46))}),
(F,ER,25,[164,78,374,240,222,142],"Elden Ring paired right extensions. First lower, second higher. Moving side camera. Blade turns during first attack. Use timing, reach/retraction and leg separation, never treat both as confirmed axial thrusts.",
"head belt right_wrist left_wrist front_knee rear_foot front_foot",{
792:("ready",(78,29),(76,78),(69,81),None,(80,104),(61,134),(85,123)),
798:("load",(88,46),(85,86),(89,64),None,(105,95),(68,123),(84,132)),
802:("first",(125,57),(109,88),(148,79),(91,78),(135,98),(67,120),(149,123)),
806:("turn",(123,57),(113,86),None,(94,82),(137,99),(89,122),(147,125)),
812:("reload",(116,57),(111,89),None,(77,84),(133,105),(69,126),(145,129)),
816:("second",(134,52),(112,85),(168,55),(108,74),(146,94),(81,122),(150,126)),
820:("follow",(136,54),(119,92),(160,38),None,(140,101),(90,122),(134,128)),
832:("recover",(103,52),(99,85),(111,68),(140,75),(115,100),(90,124),(108,130))}),
(F,'gS3bJ8mLc7w',349,[0,0,566,318,211,119],"Resident Evil 4 remake knife tutorial. Isolated direct reach after the ready-knife demonstration. Opponent straight ahead. Camera behind actor, knife overlaps target, no blade angle. Elbow extends near the target line. Stop before the following exchange.",
"head right_shoulder right_elbow target_head",{
10611:("prepare",(57,31),(75,50),(87,82),(119,49)),
10615:("load",(57,32),(80,52),(101,69),(108,55)),
10619:("extend",(58,39),(83,55),(92,61),(102,55)),
10623:("reach",(63,41),(81,55),(92,64),(101,58)),
10627:("response",(63,39),(80,52),None,(106,48)),
10631:("withdraw",(57,35),(79,55),(88,77),(115,46)),
10635:("return",(53,38),(75,60),(80,77),(130,43)),
10639:("reset",(50,37),(73,56),(74,77),(143,55))}),
]
# fmt: on


def run():
    raw, d, a = read(SRC)
    h.check(sha256(raw).hexdigest() == h.MODEL, "428")
    spec = json.loads(
        (h.BASE.parents[1] / "Data/character-anims/character-anims.json").read_bytes()
    )
    sizes = {IDLE: 60, B: 26, F: 20, S: 24, W: 24}
    data = dict(
        actor_sha256=h.MODEL,
        catalog={},
        events={},
        method="Manual screen landmarks, x right y down, 566 x 318 at 30 Hz. Allow 10px uncertainty, up to 18 under motion blur or armour. Distinct takes cannot be triangulated. No fingers or hidden joints inferred.",
    )
    hashes = json.loads((OUT / "hashes.json").read_bytes())
    rows = []
    for clip, n in sizes.items():
        c = {
            s["grip_mode"]: r
            for s in spec
            for r in s["clips"]
            if "chr_" + r["action_id"] == clip
        }
        h.check(set(c) == {"dual_wield", "one_hand_shield"}, "Modes")
        (legacy,) = [m for m in d["animations"] if m["name"] == clip]
        for s in legacy["samplers"]:
            t = a(s["input"]).reshape(-1)
            h.check(
                len(t) == n and np.allclose(t, np.arange(n) / 30, atol=1e-6), "428 keys"
            )
        data["catalog"][clip] = c
        data["events"][clip] = []
        for mode, r in c.items():
            event = {F: "ev_hit@8", S: "ev_hit@10", W: "ev_spawn_fx@11"}.get(clip, "")
            h.check(
                r["frames"] == n
                and r["loop"] == (clip == IDLE)
                and not r["root_motion"]
                and r["hand"] == ("both" if clip == B else "right"),
                "Catalog",
            )
            h.check(
                "".join(e["name"] + "@" + str(e["frame"]) for e in r["events"])
                == event,
                "Event",
            )
            h.check(
                ("Socket_HandL_Prop" in r["active_sockets"])
                == (mode == "one_hand_shield"),
                "Socket",
            )
            use = mode == "dual_wield" and any(v[0] == clip for v in studies)
            rows.append(
                dict(
                    clip=clip,
                    mode=mode,
                    hand=r["hand"],
                    frames=n,
                    event=event,
                    selected=("wand" if clip == W else "dagger") if use else "",
                    gap="shield or offhand variant requires own evidence"
                    if mode != "dual_wield"
                    else "throwing blade and gun unverified"
                    if clip == W
                    else "no matched thrust"
                    if not use
                    else "alternate weapons unverified",
                )
            )
    for clip, code, start, crop, description, labels, marks in studies:
        x, y, w, ht, sw, sh = crop
        entries = []
        for i, (phase, *pts) in marks.items():
            points = {
                key: [round(x + p[0] * w / sw, 1), round(y + p[1] * ht / sh, 1)]
                for key, p in zip(labels.split(), pts, strict=True)
                if p is not None
            }
            entries.append(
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
                url=code
                if code.startswith("https")
                else "https://www.youtube.com/watch?v="
                + code
                + "&t="
                + str(start)
                + "s",
                observations=entries,
                notes=description,
            )
        )
    (OUT / "landmarks.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf8"
    )
    with (OUT / "matrix.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    run()
