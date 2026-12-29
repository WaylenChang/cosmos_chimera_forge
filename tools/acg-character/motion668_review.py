"""Apply only mounted, receipted revisions to the local motion register."""

from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlencode
import numpy as np
from scipy.spatial.transform import Rotation as R
from motion429_rig import require
from motion430_free import axis_rotation
from motion434_screen import profile
from human_deformation import read

ART = Path(__file__).resolve().parents[2] / "Art/_incoming"
CURRENT = 667
SWITCH = 669
PACK = ART / "motion630" / str(CURRENT)
CONTRACT = ART / "motion509" / str(CURRENT)
URL = f"http://127.0.0.1:{18812 + CURRENT}/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit"
CROUCH = ["chr_crouch_" + x for x in ("enter", "idle", "exit")]
TURNS = {
    f"chr_turn{deg}_{side}": deg * sign
    for deg in (90, 180)
    for side, sign in (("l", 1), ("r", -1))
}
BLOCK = "chr_perfect_block"
REEL = "chr_atk_harpoon_reel"
VAULT = "chr_vault_obstacle"
LAND = "chr_land_heavy"
STUDY = {
    **dict.fromkeys(CROUCH, 656),
    **dict.fromkeys(TURNS, 661),
    BLOCK: 663,
    REEL: 663,
    VAULT: 664,
    LAND: 667,
}
REF = {
    656: "motion662/subframes.csv",
    661: "motion662/subframes.csv",
    664: "motion652/chr_vault_obstacle_fit.csv",
    667: "motion652/chr_land_heavy_fit.csv",
}
EXPLANATION = {
    BLOCK: "依盾反影片重建全身。第 6 幀前送，盾面朝向誤差 3.7°。雙眼到目標的射線在 85 個取樣點均未被盾遮住。手套頂部仍有細縫。",
    REEL: "第 10 幀收繩。右肘後撤，槍管下壓，目標標記從前方 3.745 公尺拉回至約 1.965 公尺。雙手載重與魚叉機構分別取自不同影片。",
    VAULT: "右側窄樁翻越。第 6–9 幀右掌向下支撐。測試支點高 1.1945 公尺，角色前進速度每秒 1.95 公尺。全寬欄杆需另驗。",
    LAND: "保留原始三點落地意圖，重新匹配雨森的腿長與臂長。末段下墜已含在髖部軌道，遊戲端不可再疊加相同位移。",
}


def note(k):
    if k in CROUCH:
        return "沿用來源上身與雙手，依雨森鞋底重定位。左腳掌貼地，右腳以前緣支撐，蹲下與起身的髖部銜接誤差低於 0.6 毫米。"
    if k in TURNS:
        t = TURNS[k]
        return (
            "沿用來源的步點與雙臂。已在髖部加入向"
            + ("左" if t > 0 else "右")
            + str(abs(t))
            + "° 轉向。遊戲控制器不可重複轉向。"
        )
    return EXPLANATION[k]


def controller(k):
    if k in TURNS:
        return dict(hips_yaw_degrees=TURNS[k], add_controller_yaw=False)
    if k == VAULT:
        return dict(
            actor_speed_z_mps=1.95,
            post_center_at_entry_m=[-0.386, 0.59725, 0.76],
            post_size_m=[0.2, 1.1945, 0.196],
            support_frames=[6, 9],
            hand="Right",
        )
    if k == LAND:
        return dict(
            hips_owns_terminal_drop=True, contact="right palm, right knee and left boot"
        )
    return {}


def audit(row, b):
    k = row["clip"]
    if k not in STUDY:
        return
    tag = str(STUDY[k])
    root = ART / ("motion" + tag)
    path = root / "views" / (k + ".json")
    raw = path.read_bytes()
    view = json.loads(raw)
    require(k == view["clip"] == view["entry"] and path.with_suffix(".jpg").exists(), k)
    proof = json.loads((root / (k + ".json")).read_bytes())
    require(
        proof["receipt"] == sha256(raw).hexdigest() and not any(proof["hits"].values()),
        k + " digit check",
    )
    frames = view["frames"]
    pose = json.loads(
        (
            root / ("support.json" if tag in ("656", "661") else "audit.json")
        ).read_bytes()
    )
    skin = (pose[k] if k in pose else pose)["skin"]
    require(
        len(skin["crossings"]) == 9
        and not any(skin["crossings"].values())
        and skin["frames"] == len(frames),
        k + " arm clearance",
    )
    bare = row["design"].startswith("bare")
    require(bare == bool(view.get("bare")), k + " item")
    row.update(
        study=tag,
        notes=note(k),
        image=f"../motion{tag}/views/{k}.jpg",
        preview=URL.replace(str(18812 + CURRENT), str(18812 + int(tag)))
        + "&"
        + urlencode({"gait": k[4:]})
        + ("&bare=1" if bare else ""),
        dressed="sampled " + tag,
    )
    if bare:
        row.update(
            digit_steps=len(frames),
            digit_fold_steps=0,
            digit_contact="no cross-digit or palm crossing detected",
        )
        row["applied_source"] = row["source"] + "，428 身材與接觸重定向"
    else:
        n = 653 if k == BLOCK else 654
        row["applied_source"] = (
            "雨森 428 休止骨架 · "
            + ("649 盾反觀測 → 653" if k == BLOCK else "654 魚叉及雙手受力投影")
            + " 全身重設計"
        )
        row["reference"] = f"../motion{n}/README.md"
    bends = []
    steps = []
    for side in ("Left", "Right"):
        arm, hand = side + "LowerArm", side + "Hand"
        q = R.from_quat([f["joints"][hand][3:] for f in frames])
        axis = b[hand][:3, 3] - b[arm][:3, 3]
        delta = R.from_matrix(b[arm][:3, :3]) * q * R.from_matrix(b[hand][:3, :3]).inv()
        swing, _ = axis_rotation(delta, axis / np.linalg.norm(axis))
        bends.append(float(np.degrees(swing.magnitude()).max()))
        steps.append(float(np.degrees((q[:-1].inv() * q[1:]).magnitude()).max()))
    row["wrist_bend"] = round(max(bends), 3)
    row["wrist_step"] = round(max(steps), 3)


def apply(items):
    _, d, a = read(ART / f"astraArt18/fitting/motion{CURRENT}/amemori_sumiha.glb")
    b = profile(d, a)
    require(STUDY.keys() <= {r["clip"] for r in items}, "revisions")
    for row in items:
        audit(row, b)


def visual(r):
    k = r["clip"]
    if k in CROUCH:
        r.update(
            visual="Left sole stays flat. Right heel rises over the forefoot. Hands remain beside the legs through the low pose.",
            issue="Knee and wrist overlap in projection. No selected arm crossings. Hem interaction deferred.",
        )
    elif k in TURNS:
        r.update(
            visual=f"Signed hip turn {TURNS[k]} degrees. Foot lift and planted intervals reviewed from front and side. Hand cameras follow the actor.",
            issue="Tassels partly obscure fingertips. Avoid adding controller yaw again.",
        )
    elif k == VAULT:
        r.update(
            gesture="Open right palm over a narrow side post.",
            rotation="Palm faces down at f6–9, then lifts off.",
            visual="Right fingers extend across the cap. The legs pass to the side.",
            issue="Requires the tested right-side support. Full-width rail not checked.",
        )
    elif k == LAND:
        r.update(
            gesture="Spread right hand on the floor.",
            rotation="Wrist extends under load with the palm downward.",
            visual="The body lowers onto the right knee, right hand and left shoe.",
            issue="Requires coordination of the final vertical travel with gameplay.",
        )
    else:
        raise ValueError(k)
