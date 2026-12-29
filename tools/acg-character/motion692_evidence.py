"""Sparse human outline measurements only. No video or extracted frames on disk."""

import csv
from motion429_hands import BASE
from PIL import Image, ImageDraw

ROOT = BASE / "motion692"
CLIP = "chr_atk_cannon_2h_arc"
MH = "https://gamewith.jp/mhwilds/461270"
GI = "https://gamewith.jp/genshin/article/show/424395"
STUDIES = {
    "hold": (
        GI,
        "bcec718176be5cf38189665bc16d3e00",
        60,
        238,
        190,
        460 / 380,
        354 / 292,
        "Standing near-arm hold. Lighter magic tool. Flat shot and camera zoom.",
    ),
    "grenade": (
        MH,
        "e6d9fff2542e1c5f451163715fd82bd6",
        60000 / 1001,
        260,
        284,
        1,
        1,
        "Heavy grenades. Far arm hidden. Rear foreshortening. Split discharge.",
    ),
    "high": (
        MH,
        "8c25612b752c282e10f44c6ccbb05865",
        60000 / 1001,
        274,
        242,
        1,
        1,
        "Elevated heavy stance against large target. Different effect. Exclude counter impact.",
    ),
}
# f native, phase, design key, visible anatomical right shoulder / elbow / wrist,
# item or FX marker, marker type. Missing and partial readings remain blank.
# fmt: off
MARKS={
 'hold':[
 (146,'hold',9,(112,168),(167,178),(183,146),(256,137),'front'),
 (154,'hold',9,(111,168),(164,177),(180,145),(257,139),'front'),
 (162,'hold',10,(111,168),(165,178),(182,146),(259,139),'front'),
 (166,'hold',10,(112,168),(165,178),(182,146),(259,139),'front'),
 (173,'flash',18,None,None,None,(245,139),'bloom'),
 (182,'after',21,(81,181),(128,192),None,None,'overexposed')],
 'grenade':[
 (35,'collect',0,(128,104),(119,129),(148,146),(226,134),'rotating_disc'),
 (44,'collect',2,(105,94),(110,118),(144,147),(215,98),'rotating_disc'),
 (49,'seat',4,(119,104),(116,132),(157,158),(223,100),'rotating_disc'),
 (54,'seat',6,(144,122),(165,166),(192,169),(238,110),'rotating_disc'),
 (58,'settle',8,(143,114),(161,154),(181,171),(236,107),'rotating_disc'),
 (62,'settle',9,(144,107),(174,151),(180,176),(229,104),'rotating_disc'),
 (69,'brace',12,(142,105),(166,181),None,(225,111),'rotating_disc'),
 (78,'brace',16,(141,108),(159,181),None,(226,111),'rotating_disc'),
 (81,'brace',17,(139,109),(157,184),None,None,'actuation_text'),
 (82,'onset',18,(138,110),(154,190),None,None,'camera_kick'),
 (83,'flash',18,None,(150,197),None,(169,113),'flash'),
 (85,'retreat',19,(130,120),(158,204),None,(210,116),'disc_rim'),
 (88,'lift',20,(119,113),(157,196),None,(224,96),'disc_rim'),
 (93,'lift',21,(123,110),(151,193),None,(228,84),'disc_rim'),
 (99,'high',22,(124,106),(146,183),None,(218,66),'disc_rim'),
 (109,'return',25,(131,101),(157,176),None,(217,58),'disc_rim'),
 (119,'return',28,(130,104),(155,176),None,(228,85),'disc_rim'),
 (132,'return',32,(130,112),(160,189),None,(227,110),'disc_rim')],
 'high':[
 (44,'raised',13,(155,156),(154,193),(190,199),(291,53),'shaft'),
 (82,'raised',15,(154,161),(149,202),(182,211),(294,82),'shaft'),
 (105,'raised',16,(150,163),(151,207),(186,215),(294,81),'shaft'),
 (119,'raised',17,(158,165),(150,208),(187,216),(294,82),'shaft'),
 (124,'raised',17,(157,162),(150,208),(186,215),(294,83),'shaft'),
 (130,'raised',17,(157,165),(150,209),(186,217),(294,83),'shaft'),
 (137,'rotate',None,(167,165),(173,205),None,(269,54),'shaft'),
 (149,'rotate',None,(171,160),(181,207),None,None,'bloom'),
 (164,'rotate',None,(172,155),(185,203),None,None,'bloom'),
 (198,'charged',None,(176,154),(187,201),None,None,'foreshortened')],
}
# fmt: on
def export():
    ROOT.mkdir(exist_ok=True)
    rows = []
    pic = Image.new("RGB", (6 * 204, 6 * 154), "#111c26")
    draw = ImageDraw.Draw(pic)
    for group, records in MARKS.items():
        page, id, fps, x, y, sx, sy, note = STUDIES[group]

        def native(a):
            return (round(x + a[0] * sx, 1), round(y + a[1] * sy, 1)) if a else None

        def xy(a):
            return "/".join(map(str, a)) if a else ""

        def delta(a, b):
            return xy([round(v - u, 1) for u, v in zip(a, b)]) if a and b else ""

        for f, phase, key, S, E, W, U, kind in records:
            a, b, c, p = map(native, (S, E, W, U))
            url = "https://img.gamewith.jp/common_movies/" + id + ".mp4"
            shadow = f >= 69 and group == "grenade"
            row = dict(
                clip=CLIP,
                source=group,
                page=page,
                url=url,
                fps=fps,
                frame=f,
                seconds=round(f / fps, 6),
                phase=phase,
                design_key=key,
                R_shoulder=xy(a),
                R_elbow=xy(b),
                R_wrist=xy(c),
                L_shoulder="",
                L_elbow="",
                L_wrist="",
                upper=delta(a, b),
                forearm=delta(b, c),
                reach=delta(a, c),
                item_xy=xy(p),
                cue=kind,
                certainty="low" if shadow or not c else "coarse",
                uncertainty_px="18-26" if shadow else "10-17",
                limitation=note,
            )
            row["obscuration"] = (
                "Lower arm folds over the rear grip. Cuff or edge may bias elbow. Wrist unresolved."
                if shadow
                else "Near side estimated through clothing. Far chain occluded."
            )
            i = len(rows)
            left = (i % 6) * 204
            top = (i // 6) * 154
            draw.text((left + 4, top + 4), f"{group}  f{f}  {phase}", fill="#f7f8f8")

            def point(v):
                return (left + v[0] * 0.49, top + v[1] * 0.49 + 20)

            for u, v in [(S, E), (E, W)]:
                if u and v:
                    draw.line([point(u), point(v)], fill="#70c5ea", width=3)
            for k, hue in zip(
                (S, E, W, U), ("#8caff7", "#4bdabd", "#f4fafa", "#fac56a")
            ):
                if k:
                    X, Y = point(k)
                    draw.ellipse((X - 3, Y - 3, X + 3, Y + 3), fill=hue)
            rows.append(row)
    with (ROOT / "observations.csv").open("w", encoding="utf8", newline="") as out:
        write = csv.DictWriter(out, fieldnames=list(rows[0]))
        write.writeheader()
        write.writerows(rows)
    pic.save(ROOT / "measurements.png")
    return rows


if __name__ == "__main__":
    export()
