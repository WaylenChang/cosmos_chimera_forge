"""Manual public video observations. No footage, sound, game meshes or animation tracks."""

import csv
import json
from pathlib import Path
from math import atan2, degrees

OUT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion694"
SOURCES = {
    "C": (
        "https://www.youtube.com/watch?v=DKqNpFoJ8eU",
        30,
        "566x318",
        [83, 67, 327, 264],
        "Black Flag Resynced gameplay. Near right arm visible from rear. Daylight and roof edge above a target in grass.",
    ),
    "A": (
        "https://www.youtube.com/watch?v=SZzEj2sZgek",
        30,
        "566x318",
        [0, 0, 566, 318],
        "Ghost of Tsushima, shoulder camera. Player overlay over lower screen left.",
    ),
    "B": (
        "https://www.youtube.com/watch?v=63ymZQeM-tg",
        30,
        "566x318",
        [0, 0, 566, 318],
        "Ghost of Tsushima, high bank looking into grove below. HUD, zoom and quiver occlude hands.",
    ),
    "W": (
        "https://cmsassets.rgpub.io/sanity/files/dsfx7636/game_data/d32657259d6a712ccd53a54208346f4eb105d1b2.mp4?accountingTag=WR",
        60,
        "1440x810",
        [365, 145, 980, 649],
        "Wild Rift official hero introduction, airborne close-up, crop displayed at 307x252, character facing camera right.",
    ),
    "I": (
        "https://cmsassets.rgpub.io/sanity/files/dsfx7636/game_data/d32657259d6a712ccd53a54208346f4eb105d1b2.mp4?accountingTag=WR",
        60,
        "1440x810",
        [779, 337, 1230, 810],
        "Same introduction, frontal standing recovery into idle. Crop displayed at 225x236.",
    ),
}


def collect():
    rows = []

    def observe(
        src,
        n,
        kind,
        side,
        head=None,
        shoulder=None,
        elbow=None,
        wrist=None,
        bore=None,
        tip=None,
        target=None,
        notes="",
    ):
        _, fps, _, crop, _ = SOURCES[src]

        def pixel(p):
            if not p:
                return ""
            if src == "C":
                return f"{crop[0] + p[0]},{crop[1] + p[1]}"
            if src in ("A", "B"):
                return f"{p[0]},{p[1]}"
            return f"{crop[0] + 2 * p[0]},{crop[1] + 2 * p[1]}"

        tilt = (
            round(degrees(atan2(bore[1] - tip[1], tip[0] - bore[0])), 2)
            if bore and tip
            else ""
        )
        rows.append(
            dict(
                clip="chr_wpn_blowgun_idle"
                if kind == "carry"
                else "chr_atk_blowgun_shot",
                source=src,
                key=n,
                seconds=round(n / fps, 5),
                phase=kind,
                side=side,
                head=pixel(head),
                shoulder_region=pixel(shoulder),
                elbow_region=pixel(elbow),
                wrist_region=pixel(wrist),
                tube_near_visible=pixel(bore),
                muzzle_region=pixel(tip),
                aim_screen_elevation_deg=tilt,
                target=pixel(target),
                notes=notes,
            )
        )

    for f, head, shoulder, elbow, wrist in [
        (40666, (181, 193), (200, 236), (214, 277), (235, 303)),
        (40674, (198, 191), (219, 232), (228, 268), (243, 291)),
        (40682, (207, 192), (225, 229), (235, 265), (249, 285)),
        (40690, (210, 191), (226, 228), (238, 262), (249, 281)),
        (40706, (211, 191), (227, 227), (238, 262), (249, 280)),
        (40714, (211, 191), (227, 227), (238, 262), (249, 280)),
    ]:
        observe(
            "A",
            f,
            "carry",
            "right",
            head,
            shoulder,
            elbow,
            wrist,
            notes="Post-aim, lowered right arm. Shoulder armour and bent sleeve approximated. Wrist armour visible. Tube axis hidden. Camera recedes.",
        )
    for f, head, shoulder, target in [
        (40472, (99, 171), (127, 236), (269, 174)),
        (40496, (99, 171), (127, 236), (290, 175)),
        (40508, (99, 171), (127, 236), (296, 174)),
        (40526, (96, 171), (127, 236), (291, 176)),
    ]:
        observe(
            "A",
            f,
            "aim",
            "right",
            head,
            shoulder,
            target=target,
            notes="Rear view, shoulder armour only. Target centre right and high. No reliable muzzle, wrist or release.",
        )
    for f, head, shoulder, tip, target in [
        (29921, (131, 248), (112, 292), (170, 310), (207, 160)),
        (29926, (78, 247), (76, 297), None, (245, 163)),
        (29931, (81, 225), (104, 290), None, (286, 156)),
        (29936, (91, 201), (117, 259), None, (298, 150)),
        (29946, (99, 176), (127, 242), None, (304, 146)),
        (29956, (92, 164), (121, 221), None, (306, 151)),
        (29966, (120, 228), (111, 267), (158, 290), None),
        (29971, (144, 237), (116, 280), (176, 309), None),
    ]:
        observe(
            "B",
            f,
            "aim" if f < 29956 else "lower",
            "right",
            head,
            shoulder,
            tip=tip,
            target=target,
            notes="Armour cap estimate. End of a low narrow shaft is a candidate only, partly covered. Camera zoom changes scale. Target below on terrain.",
        )
    for f, elbow, wrist, bore, tip, note in [
        (
            56,
            (75, 126),
            (99, 100),
            (117, 106),
            (174, 94),
            "Upward view. Elbow inferred from green arm guard edge.",
        ),
        (58, (88, 140), (111, 123), (129, 118), (202, 101), "Face comes level."),
        (
            60,
            (99, 156),
            (119, 148),
            (144, 144),
            (230, 130),
            "Tube settles. No discharge visible yet.",
        ),
        (
            61,
            (98, 156),
            (119, 148),
            (145, 148),
            (235, 135),
            "First visible purple flash in the inspected consecutive frames.",
        ),
        (63, (107, 159), (127, 153), (154, 154), (244, 146), "Flash covers rim."),
        (
            65,
            (123, 158),
            (143, 155),
            (172, 158),
            (260, 158),
            "Horizontal separation streak to screen right.",
        ),
        (67, (137, 161), (153, 158), (183, 162), (266, 162), "Streak extends right."),
        (
            70,
            (150, 160),
            (166, 159),
            (189, 164),
            (280, 175),
            "Muzzle lowers before body turns.",
        ),
    ]:
        observe(
            "W",
            f,
            "close_shot",
            "right",
            elbow=elbow,
            wrist=wrist,
            bore=bore,
            tip=tip,
            notes=note
            + " Shoulder hidden. Tube near value is visible shaft at glove, not anatomical lips.",
        )
    for f, elbow, wrist, bore, tip in [
        (125, (124, 83), (144, 79), (152, 68), (186, 97)),
        (150, (151, 139), (160, 154), (109, 143), (196, 187)),
        (220, (152, 141), (162, 157), (126, 153), (191, 186)),
        (315, (153, 140), (162, 157), (127, 153), (192, 186)),
    ]:
        observe(
            "I",
            f,
            "carry",
            "left",
            elbow=elbow,
            wrist=wrist,
            bore=bore,
            tip=tip,
            notes="Low left-hand grasp, mouthpiece and flared end. Shoulder obscured by scarf and pack. Golden hanging accessory excluded. Frame 125 still recovering.",
        )
    for f, shoulder, elbow, wrist in [
        (40312, (221, 218), (234, 256), (247, 268)),
        (40314, (207, 226), (222, 261), (238, 277)),
        (40316, (191, 231), (195, 270), (217, 280)),
        (40317, (178, 235), (177, 282), (202, 291)),
    ]:
        observe(
            "A",
            f,
            "prepare",
            "right",
            shoulder=shoulder,
            elbow=elbow,
            wrist=wrist,
            notes="Turning into weapon selection. Wrist at belt. Subtitles cross cuff, no tube contact claim.",
        )
    for f, head, tip in [
        (40394, (162, 241), (181, 251)),
        (40398, (163, 223), None),
        (40400, (162, 222), None),
        (40401, (162, 222), None),
        (40407, (162, 222), None),
    ]:
        observe(
            "A",
            f,
            "release",
            "unknown",
            head=head,
            tip=tip,
            target=(282, 158),
            notes="At 40394 the tiny tube-end candidate is uncertain. Overlay hides tip thereafter. Reticle on target. First clear streak at 40400, impact glint at 40407. Player overlay covers near arm.",
        )
    for f, shoulder, elbow, wrist in [
        (30085, (205, 229), (213, 279), (235, 289)),
        (30087, (198, 228), (205, 274), (225, 287)),
        (30089, (183, 235), (188, 278), (212, 300)),
        (30090, (174, 244), (173, 287), (202, 307)),
    ]:
        observe(
            "B",
            f,
            "prepare",
            "right",
            shoulder=shoulder,
            elbow=elbow,
            wrist=wrist,
            notes="Near right arm is still low as HUD enters. Visible contralateral arm initiates preparation. No claim the low right wrist holds the tube.",
        )
    for f in [30101, 30102, 30103]:
        observe(
            "B",
            f,
            "aim",
            "unknown",
            head=(159, 247),
            tip=(186, 271),
            notes="A short shaft emerges at mouth height. Lower waist shaft is separate. Proximal joints occluded, hand side unclear.",
        )
    for f, s, e, w, t, target, note in [
        (
            1625,
            (68, 85),
            (105, 135),
            (124, 95),
            (175, 158),
            (197, 90),
            "Initial lowered aim.",
        ),
        (
            1635,
            (66, 84),
            (104, 133),
            (122, 94),
            (176, 157),
            (197, 90),
            "Held on rooftop.",
        ),
        (
            1653,
            (68, 84),
            (106, 132),
            (122, 92),
            (172, 156),
            (198, 90),
            "Before final lift.",
        ),
        (
            1655,
            (65, 83),
            (105, 130),
            (121, 88),
            (172, 138),
            (198, 90),
            "Beginning lift.",
        ),
        (
            1656,
            (64, 83),
            (106, 128),
            (116, 82),
            (169, 129),
            (198, 90),
            "Elbow swings outward as wrist rises.",
        ),
        (
            1657,
            (68, 81),
            (111, 121),
            (111, 73),
            (165, 117),
            (198, 90),
            "Wrist above elbow.",
        ),
        (
            1658,
            (69, 83),
            (111, 114),
            (107, 58),
            (158, 77),
            (198, 90),
            "Shaft approaches horizontal.",
        ),
        (
            1659,
            (73, 83),
            (111, 106),
            (104, 47),
            (156, 51),
            (198, 90),
            "Camera angle changes.",
        ),
        (
            1660,
            (76, 79),
            (112, 108),
            (109, 49),
            (160, 49),
            (198, 90),
            "Upper arm foreshortened. Tube almost horizontal.",
        ),
        (1661, (84, 83), (119, 112), (115, 53), (164, 51), (197, 90), "Brief hold."),
        (
            1663,
            (90, 84),
            (125, 117),
            (119, 59),
            (164, 63),
            (196, 90),
            "Tube starts to lower.",
        ),
        (
            1664,
            (91, 83),
            (128, 122),
            (120, 63),
            (164, 75),
            (196, 90),
            "First clear white streak near target.",
        ),
        (
            1665,
            (93, 81),
            (128, 121),
            (121, 73),
            (164, 81),
            (196, 90),
            "Streak near target.",
        ),
        (1668, (93, 92), (122, 123), (124, 94), (165, 123), (196, 90), "Recovery."),
        (
            1675,
            (78, 92),
            (113, 139),
            (134, 131),
            None,
            (196, 90),
            "Muzzle crosses crop boundary. Other hand separates.",
        ),
        (
            1690,
            (67, 91),
            (107, 128),
            (127, 98),
            (176, 157),
            (196, 90),
            "Lowered ready again.",
        ),
    ]:
        observe(
            "C",
            f,
            "carry" if f < 1653 or f == 1690 else "close_shot",
            "right",
            shoulder=s,
            elbow=e,
            wrist=w,
            bore=w if t else None,
            tip=t,
            target=target,
            notes=note
            + " Shoulder cap, elbow guard and wrist cuff are surface landmarks. Near shaft point approximated at cuff. Far hand also near instrument.",
        )
    OUT.mkdir(exist_ok=True, parents=True)
    with (OUT / "observations.csv").open("w", newline="", encoding="utf8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / "sources.json").write_text(json.dumps(SOURCES, indent=2) + "\n")


if __name__ == "__main__":
    collect()
