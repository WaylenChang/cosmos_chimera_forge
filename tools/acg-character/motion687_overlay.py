"""Overlay the replay-matched game import candidate on the immutable 667 comparison."""

from hashlib import sha256
from urllib.parse import urlsplit
import json
import csv
from PIL import Image
from motion668_review import PACK, ART
from motion429_rig import require


def overlay(rows):
    folder = PACK / "standalone"
    if (PACK / "climb" / "manifest.json").exists():
        folder = PACK / "climb"

    if (PACK / "gear" / "manifest.json").exists():
        folder = PACK / "gear"
    if (PACK / "support" / "manifest.json").exists() and (
        ART / "motion706/switches.json"
    ).is_file():
        folder = PACK / "support"
    if (PACK / "roll" / "manifest.json").exists() and (
        ART / "motion708/switches.json"
    ).is_file():
        folder = PACK / "roll"

    for sub, proof in [("archery", 718), ("weapons", 724),("recovery",734)]:
        if (
            (PACK / sub / "manifest.json").exists()
            and (PACK / sub / "axes.csv").exists()
            and (ART / f"motion{proof}/switches.json").is_file()
        ):
            folder = PACK / sub

    def read(p):
        return json.loads(p.read_bytes())

    meta = read(folder / "manifest.json")
    tag = int(meta["stage"])
    require(
        meta["sha256"]
        == meta["playback"]["sha256"]
        == sha256((folder / "Amemori-428-motions.glb").read_bytes()).hexdigest(),
        "pack",
    )
    require(
        read(folder / "adapter.json")["glb_sha256"] == meta["sha256"], "branch index"
    )
    with (folder / "review.csv").open(encoding="utf8") as f:
        rec = {r["clip"]: r for r in csv.DictReader(f)}
    require(
        len(rec) == len(rows) == 213
        and sum(bool(x["changed"]) for x in rec.values()) == meta["baked"],
        "replay",
    )
    with (ART / "motion684/coverage.csv").open(encoding="utf-8-sig") as f:
        coverage = {r["clip"]: r["tier"] for r in csv.DictReader(f)}
    require(len(coverage) == 27, "coverage")
    with (folder / "hands.csv").open(encoding="utf-8-sig") as f:
        keys = {r["clip"]: int(r["keys"]) for r in csv.DictReader(f)}

    def tiers(path, groups):
        with (ART / path).open(encoding="utf-8-sig") as f:
            return max(
                sum(all(r.get(x, "").strip() for x in group) for group in groups)
                for r in csv.DictReader(f)
            )

    if tag >= 698:
        axes = ["shoulder", "elbow", "wrist"]
        scores = {
            "chr_atk_sword_1h_sweep": tiers(
                "motion691/observations.csv", [["sword_" + x for x in axes]]
            ),
            "chr_atk_cannon_2h_arc": tiers(
                "motion692/observations.csv",
                [[side + x for x in axes] for side in ("L_", "R_")],
            ),
            "chr_sup_war_banner_plant": tiers(
                "motion695/standoff/observations.csv",
                [[side + x for x in axes] for side in ("near_", "far_")],
            ),
        }
        with (ART / "motion694/observations.csv").open(encoding="utf8") as f:
            obs = list(csv.DictReader(f))
            for clip in ("chr_atk_blowgun_shot", "chr_wpn_blowgun_idle"):
                scores[clip] = max(
                    int(all(r.get(x + "_region", "") for x in axes))
                    for r in obs
                    if r["clip"] == clip
                )
        for k, count in scores.items():
            require(coverage[k] == "partial", k + " supplement")
            coverage[k] = ["partial", "one_chain", "two_chains"][count]
    for r in rows:
        r["keys"] = keys[r["id"]]
        r["tier"] = coverage.get(r["id"], "")
        k = r["id"]
        v = rec[k]
        r["baked"] = bool(v["changed"])
        r["err"] = float(v["peak_deg"])
        r["live"] = r["live"].replace(
            urlsplit(r["live"]).netloc, "127.0.0.1:" + str(18812 + tag)
        )
        n = int(v["room"])
        r["candidate"] = int(v["contacts120"]) if r["bare"] else None
        report = {683: 682, 679: 678, 690: 693}.get(n, 676)
        r["report"] = f"../motion{report}/{k}.json"
        if n in (705, 707) or (n==730 and r["bare"]):
            r["report"] = f"../motion{n}/{k}-120.json"
        if r["bare"]:
            proof = read(ART / "motion438" / r["report"])
            require(
                proof["clip"] == k
                and proof["rate"] == 120
                and len(proof["hits"]) == r["candidate"],
                k + " evidence",
            )
        if k == "chr_field_deploy":
            r.update(
                independent="../motion674/README.md",
                priority="第 30 幀以玩家腳下為場域中心。事件前後支撐腳穩定，整段仍可見滑步。",
                note="無持物。場域固定於世界座標，手掌朝向不決定生成位置。",
            )
        if n <= 667:
            continue
        root = ART / f"motion{n}"
        src = root / "views" / (k + ".json")
        require(sha256(src.read_bytes()).hexdigest() == v["receipt"], k + " receipt")
        data = read(src)
        with Image.open(src.with_suffix(".jpg")) as image:
            require(
                image.width == 318 * len(data["cols"]) and image.height in (1312, 1968),
                k + " evidence",
            )
            size = image.height // 328
        digits = read(root / (k + ".json"))
        require(
            not any(digits["hits"].values()) and digits["receipt"] == v["receipt"],
            k + " digits",
        )
        r.update(
            study=str(n),
            cols=data["cols"],
            views=size,
            steps=len(data["frames"]),
            pic=f"../motion{n}/views/{k}.jpg",
            checked=True,
            priority="",
            test=f"../motion{n}/audit.json",
            insight="已核對試播關節旋轉及兩手五指。",
            bend=None,
        )
        if n==730 and r["bare"]:
            require(proof["source"]==sha256((ART/f"motion729/F/body/{k}.npz").read_bytes()).hexdigest(),k+" support")
            v=read(ART/"motion729/F/screen.json")[k]
            a,b=v["base"],v["proposed"]
            r.update(note=f"承重段右鞋水平累計滑移從 {a['load']:.0f} 降至 {b['load']:.0f} mm。修正右腿三骨，保留原根骨、軀幹和手勢。",
                     priority=f"仍有滑移。回正後直接混合到待機，右鞋最低點低於地面 {-v['level'][1]['floor']:.1f} mm，需地面補償。",
                     insight="承重窗按 120 Hz 量測。直接混合為 200 毫秒測試，保留水平終點並將高度和轉角轉到待機。背包會碰地。",
                     independent="../motion729/F/screen.json")
        elif n==730:
            r.update(note="左拇指朝矛尾、右拇指朝矛尖，跟四段攻擊同向。保留矛身原軌道。",
                     independent="../motion728/README.md",insight="進出動作需加握點銜接，直接切換仍會跳位。格擋鞋底仍有 1.65 mm 地面偏差。")
        elif n == 715:
            spear = "spear" in k
            r.update(
                independent="../motion711/README.md"
                if spear
                else "../motion709/README.md",
                insight="矛尖軌道逐幀比對相符。格擋維持雙手正握，攻擊的右掌向矛尾移 56 mm。待機切入仍需試玩。"
                if spear
                else "弓箭位置與離弦時點逐幀比對相符。保留手指彎曲，重算雙臂與手腕，扇射及拉弓另調鎖骨。",
            )
        elif n in (716, 723):
            event = read(ART / "motion723/events.json")[k]
            require(event["study"] == root.name, k + " event")
            trial = read(root / "audit.json")[k]["trial"]
            design = trial["design"]
            r.update(
                independent="../motion723/events.json",
                insight="依原影片設計和 428 身形重算，核對試播時雙手、武器與軀幹。銜接仍待遊戲實測。",
            )
            if design == 710:
                r.update(
                    independent="../motion710/README.md",
                    note="左盾高舉，右劍正握從盾下橫掃。第 12 幀命中腰腹，高度 0.868 m。能看見對手臉部，盾面仍遮住接觸點。",
                    source="雨森 428 休止骨架 · 578 持盾橫斬投影 → 710 正握全身重設計",
                )
            elif design == 495 and n == 716:
                r.update(
                    independent="../motion717/README.md",
                    insight="左手托劍，右手握柄。240 Hz 檢查 249 個時刻，劍與胸部最小距離約 40 mm。",
                )
            elif n == 723:
                r.update(
                    independent="../motion721/README.md"
                    if design == 495
                    else "../motion723/events.json",
                    insight=f"第 {event['frame']} 幀距設計目標 {event['offset_mm']:.1f} mm。以試播中實際武器位置計算，遊戲判定範圍待驗。",
                )
            elif design == 576:
                r["insight"] = (
                    "重算雙手與肘部支撐。舊候選有 237 幀右小臂碰身體，現有 237 個時間點未再測到。"
                )
        elif n == 673:
            r["note"] = (
                "第 4 幀右前臂向外調整 4.9°，中指已離開下巴。手腕與手指原鍵保留，快速回身節奏不變。"
            )
        elif n == 679:
            r["note"] = (
                "落地時左上臂避開左腿，第 11–12 幀增加不到 0.7°。第 9–15 幀已用 480 Hz 加密檢查。"
            )
        elif n == 683:
            r.update(
                note="保留根骨位移、足趾、手腕與五指。髖部高度配合身體翻滾，修正收腿時左手穿插。",
                priority="翻滾起身速度快，近地接觸時間短，持續承重與遊戲銜接仍待驗證。",
                independent="../motion677/README.md",
            )
        elif n == 705:
            require(
                k == "chr_field_deploy"
                and proof["source"]
                == sha256((ART / f"motion701/body/{k}.npz").read_bytes()).hexdigest(),
                "field",
            )
            r.update(
                note="維持原手勢和第 30 幀腳下生成位置。調整雙腿六條旋轉，支撐點水平位移由左右 50.75、72.49 毫米降至 0.145、0.083 毫米。",
                independent="../motion701/details.jpg",
                test="../motion701/README.md",
                insight="右上臂與腿在第 23–34 幀以 120 Hz 複測，45 個樣本均未交穿。保留原有腋下摺疊。腳跟隨下蹲抬起。",
            )
        elif n == 707:
            require(
                proof["source"]
                == sha256((ART / f"motion702/body/{k}.npz").read_bytes()).hexdigest(),
                "roll phase",
            )
            with (ART / "motion702/audit.csv").open(encoding="utf-8-sig") as f:
                measure = {x["version"]: x for x in csv.DictReader(f) if x["clip"] == k}
            a, b = measure["698"], measure["B"]
            r.update(
                note=f"保持根骨位移、原時戳和第 16 幀事件，雙手隨全身同步。起身最大離地從 {float(a['gap_peak']):.1f} 降至 {float(b['gap_peak']):.1f} 毫米。頭部上升峰值從 {float(a['Head_peak_up']):.1f} 降至 {float(b['Head_peak_up']):.1f} 公尺／秒。",
                priority=f"回正時右腳近地水平平均速度仍有 {float(b['R_near_mean_mps']):.2f} 公尺／秒，需複查滑移與遊戲位移銜接。",
                independent="../motion702/audit.csv",
                insight="裸模支撐按 480 Hz 比對，翻身時背包會穿地。保留原手腕及五指旋性。",
            )
            if tag >= 723:
                with (ART / "motion725/blend.csv").open(encoding="utf8") as stream:
                    comparison = next(
                        v
                        for v in csv.DictReader(stream)
                        if v["clip"] == k and float(v["ms"]) == 200
                    )
                worse = float(comparison["base_floor_mm"]) - float(
                    comparison["trial_floor_mm"]
                )
                r["insight"] += (
                    f" 720 候選在 200 毫秒待機混合時，右鞋移動 {float(comparison['base_travel_mm']):.0f} → {float(comparison['trial_travel_mm']):.0f} 毫米，最低點再下沉 {worse:.1f} 毫米，未採用。"
                )
                r["independent"] = "../motion725/blend.csv"
        elif n == 685:
            r.update(
                note="依補測的近側手臂與時相重新設計全身。雙手貼合八角杖身，第 18 幀以 26° 出射，命中前方 5.8 公尺處。",
                insight="對側手臂與彈道由遊戲設計補足。拇指末端尚有約 1.9 毫米空隙。",
                source="428 身形、647 影片投影與 672 B 全身重設計",
                ref="../motion672/README.md",
                independent="../motion672/clearance/672_hands.jpg",
            )
        elif n == 690:
            r.update(
                note="平台高 1.755 公尺。先雙掌承力，再移手推起、右腳先上台，最後雙腳站穩。位移已包含在髖部。",
                insight="依此測試平台調整。其他高度、轉接與遊戲碰撞待驗。",
                independent="../motion671/hinge/steps_4.csv",
            )
        elif n in (696, 697, 698):
            folderID, description, caveat = {
                "chr_atk_sword_1h_sweep": (
                    "691",
                    "右手橫斬，左盾退向身側。第 12 幀劍刃通過目標，偏差 2.28 毫米。",
                    "實測 8 幀劍側肩肘腕。盾側與手指由雨森握點補足。",
                ),
                "chr_atk_cannon_2h_arc": (
                    "692",
                    "雙手重弩第 18 幀仰角 23° 發射，第 22 幀後座仰角 33°。",
                    "站姿擲彈與高仰位分段觀測。出射方向清楚，7 個取樣點雙眼看不見地面預覽落點。",
                ),
                "chr_sup_war_banner_plant": (
                    "695/standoff",
                    "右手在上、左手在下。第 20 幀旗桿觸地，第 28 幀旗面展開，雙手留在原桿。",
                    "側視影片可見抬桿、跨步、接地及鬆手。雨森改為站穩持續握桿。換算深度及握距依 428 身形。",
                ),
                "chr_wpn_blowgun_idle": (
                    "694",
                    "右手在腰側低持，左手放鬆配重。保留呼吸循環。",
                    "低姿和管身方向分別量測，參考中的左手握管依遊戲掛點改為右手。",
                ),
                "chr_atk_blowgun_shot": (
                    "694",
                    "右手抬管至唇前。第 14 幀射出一支箭，吹管仍在右手，目標距管口 3.6 公尺。",
                    "抬手與出手採不同片段。出手近景的肩部受遮擋，未從管口位置反推可見關節。",
                ),
            }[k]
            r.update(
                note=description,
                insight=caveat,
                ref=f"../motion{folderID}/README.md",
                extra=f"../motion{folderID}/observations.csv",
                source=f"428 身形與 {folderID} 影片關節投影，重新設計全身骨架。",
            )
        else:
            raise ValueError(k)
    require(all(r["keys"] > 0 for r in rows), "keys")
    return dict(version=tag, folder=folder.name, baked=meta["baked"])
