"""Design a braced staff plant on the 428 bind from sparse lateral observations."""

import csv
import hashlib
import sys
from unittest.mock import patch
import numpy as np
from scipy.interpolate import PchipInterpolator
import motion589_body as rig
import motion589_check as review
import motion589_grip as grip

ROOT = rig.h.BASE / "motion695/standoff"
OUT = ROOT / "body"
RECORDS = """frame,near_shoulder,near_elbow,near_wrist,far_shoulder,far_elbow,far_wrist,head,pelvis,lead_knee,lead_ankle,pole_bottom,phase
934,143/107,153/137,162/170,109/105,93/135,88/169,129/75,132/158,107/215,101/270,,ready
942,139/108,153/135,143/166,,,109/161,123/76,135/161,118/212,128/256,,turn
946,128/111,137/138,115/175,,,108/160,116/79,134/165,108/216,128/259,,catch
948,129/111,133/140,105/169,,,109/154,115/83,135/168,118/219,133/267,116/213,grip
950,125/110,130/139,92/154,,,96/143,110/84,130/168,112/208,125/251,106/213,move
952,123/109,115/139,88/137,,,97/125,110/83,130/162,110/210,127/249,89/184,load
954,123/108,100/127,89/125,,,99/107,115/81,125/154,110/205,124/250,81/155,raise
956,123/107,91/122,85/111,,106/109,97/87,115/83,122/154,104/206,123/249,72/138,raise
958,121/105,89/116,82/100,,107/103,104/70,119/78,120/151,104/205,116/248,67/127,raise
960,123/108,88/112,84/90,,108/91,109/55,123/83,119/151,104/206,119/250,65/122,raise
962,120/110,93/107,85/83,,99/77,102/39,122/80,111/155,95/208,110/253,71/118,stride
964,121/112,101/110,96/77,,108/70,109/31,127/84,115/157,95/213,110/260,82/118,stride
966,129/118,118/112,109/74,,115/66,112/24,129/92,114/167,97/217,109/258,99/128,stride
968,131/121,126/124,117/82,,,116/31,135/98,119/177,94/218,108/256,115/141,drop
970,137/131,,115/113,,,115/47,133/111,132/191,97/226,106/260,115/176,drop
971,150/142,,123/139,129/124,108/105,120/64,139/114,136/196,99/223,107/255,122/201,drop
972,161/153,171/185,136/167,137/131,113/117,128/87,147/124,137/197,98/224,105/257,134/225,drop
973,171/161,183/201,149/202,139/134,117/140,137/113,156/131,138/198,100/229,104/258,144/253,brake
974,176/165,186/211,159/222,140/144,123/165,,159/138,139/199,101/230,103/257,147/296,plant
975,177/171,189/214,160/237,139/153,126/178,140/184,165/141,144/201,103/230,103/258,146/316,contact
976,184/175,196/216,171/239,144/156,127/184,142/189,170/147,147/202,105/233,100/256,148/316,load
978,195/177,209/218,,149/157,128/186,141/190,181/152,154/202,104/235,100/256,154/316,release
982,197/177,221/207,,154/155,128/187,144/191,190/151,156/204,107/238,98/257,154/316,release"""


def plan(grid):
    obs = {int(r["frame"]): r for r in csv.DictReader(RECORDS.splitlines())}

    def coord(i, name):
        return np.asarray(obs[i][name].split("/"), float)

    height = coord(934, "lead_ankle")[1] - coord(934, "head")[1]
    hip_drop = (coord(975, "pelvis")[1] - coord(964, "pelvis")[1]) / height
    rise = (coord(950, "near_wrist")[1] - coord(966, "near_wrist")[1]) / height
    # A shorter actor, lower two-hand grip and a rigid planted pose require a smaller excursion.
    rise = np.clip(0.57 * rise, 0.195, 0.25)
    drop = np.clip(hip_drop * 0.64, 0.104, 0.143)
    print("rise and drop", rise, drop)
    # Positions are in metres in the 428 actor frame. Orientations are in degrees,
    # with the final two pole-vector parameters in radians.
    # fmt: off
    poses={
    0:[.012,.767,-.009,6,5,3,9],
    3:[.022,.731,-.014,11,11,5,10],
    6:[.018,.723,-.006,12,12,3,6],
    9:[.004,.759,.002,7,5,-4,0],
    12:[-.011,.792,.005,3,-3,-7,-6],
    14:[-.028,.799,.009,2,-8,-8,-20],
    16:[-.047,.787,.017,5,-17,-4,-39],
    18:[-.058,.744,.023,10,-21,6,-63],
    20:[-.056,.831-drop,.024,13,-24,11,-73],
    21:[-.061,.824-drop,.026,14,-25,13,-73],
    24:[-.058,.839-drop,.025,13,-25,12,-73],
    29:[-.052,.733,.024,12,-24,6,-73],
    35:[-.049,.742,.019,9,-24,2,-73]}
    # fmt: on
    x = PchipInterpolator(list(poses), list(poses.values()))(grid)
    # Preserve the game-owned panel animation independently of skeletal sampling.
    opening = {
        0: 0,
        4: 0,
        8: 0,
        11: 0,
        14: 0,
        16: 0,
        18: 0.04,
        20: 0.18,
        21: 0.38,
        24: 0.82,
        28: 1,
        35: 1,
    }
    # Fit the reach and swivel planes to the two measured grip heights and the shorter forearms.
    anchors = {
        0: [0.018, 1.148, 0.336, 10, 0, -40, 1.09, 41, 1.34],
        3: [0.045, 1.114, 0.331, 15, 2, -44, 1.31, 48, 1.31],
        6: [0.051, 1.129, 0.343, 7.9, -5.3, -36.6, 1.04, 56, 1.31],
        9: [0.017, 1.216, 0.336, -6, -13, -31, 0.86, 55, 1.28],
        12: [-0.053, 1.305, 0.321, -10.8, -19.8, -34, 0.98, 49, 1.26],
        14: [-0.076, 1.103 + rise, 0.318, -15.7, -16.2, -40.7, 1.21, 64, 1.22],
        16: [-0.138, 1.102 + rise, 0.332, -4.2, -15, -31.7, 1.32, 72, 1.13],
        18: [-0.193, 1.241, 0.333, 10.3, -14.6, -4, 1.36, 88, 1.29],
        20: [-0.214, 1.05, 0.353, 0, 0, 18, 1.06, 100, 1.41],
        21: [-0.214, 1.05, 0.353, 0, 0, 22, 1.04, 101, 1.34],
        24: [-0.214, 1.05, 0.353, 0, 0, 23, 0.95, 100, 1.37],
        29: [-0.214, 1.05, 0.353, 0, 0, 28, 0.70, 97, 1.25],
        35: [-0.214, 1.05, 0.353, 0, 0, 30, 0.65, 91, 1.14],
    }
    grips = PchipInterpolator(list(anchors), list(anchors.values()))(grid)
    x = np.column_stack([x[:, :6], grips[:, :5], x[:, 6], grips[:, 5:]])
    return np.insert(
        x, 12, PchipInterpolator(list(opening), list(opening.values()))(grid), axis=1
    )


def main():
    raw, doc, arr = rig.read(rig.SOURCE)
    rig.require(hashlib.sha256(raw).hexdigest() == rig.h.MODEL, "bind")
    ROOT.mkdir(exist_ok=True, parents=True)
    (ROOT / "observations.csv").write_text(RECORDS + "\n")
    with patch.object(rig, "plan", plan), patch.object(rig, "OUT", OUT):
        rig.solve(doc, arr)
    print((OUT / "events.json").read_text())
    if "--check" in sys.argv:
        with (
            patch.object(review, "plan", plan),
            patch.object(review, "OUT", OUT),
            patch.object(grip, "OUT", OUT),
        ):
            grip.verify()
            review.verify()


if __name__ == "__main__":
    main()
