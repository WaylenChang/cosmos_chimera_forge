"""Generate a searchable, local-only action register with separate review dimensions."""

from hashlib import sha256
import csv
import json
from html import escape
from urllib.parse import urlencode
from collections import Counter
import motion438_stage as trial
import motion445_stage as bare
import motion441_stage as dig
import motion446_stage as arrows
import motion450_stage as ranged_room
import motion452_stage as cut_room
import motion496_stage as mining
import motion499_stage as weapons
import motion501_stage as forge
import motion508_stage as kitchen
import motion510_stage as hammers
import motion516_stage as pole
import motion518_stage as harvest
import motion522_stage as glove
import motion529_stage as travel
import motion530_stage as axes
import motion532_stage as drink
import motion541_stage as feed
import motion542_stage as chop
import motion546_stage as boom
import motion547_stage as book
import motion548_stage as blade
import motion638_stage as cast
import motion641_stage as climb
import motion668_review as review
import motion560_stage as advance
import motion566_stage as reject
import motion580_stage as pouch
import motion572_stage as magic
import motion579_stage as guard579
import motion582_stage as ground
import motion584_stage as solo
import motion585_stage as raised
import motion594_stage as flag
import motion605_stage as dagger
import motion606_stage as vessels
import motion609_stage as launcher
import motion612_stage as twincast
import motion613_stage as twincut
import motion615_stage as glider
import motion618_stage as maul
import motion619_stage as focus619
import motion622_stage as riders
import motion623_stage as beltknife
import motion627_stage as sickles
import motion628_stage as tube628
import motion632_stage as reap632
import motion633_stage as lines633
import motion601_stage as bigblade
import motion587_stage as swing
import motion492_stage as ledge_room
import motion488_stage as sleeve_room
import motion484_stage as last_room
import motion476_stage as seed_room
import motion475_stage as palms
import motion470_stage as pair_room
import motion466_stage as table_room
import motion468_stage as plant_room
import motion469_stage as floor_room
import motion458_stage as fishing_room
import motion457_stage as break_room
from motion429_rig import require

ROOT = trial.OUT
ART = ROOT.parent
SRC = ART / "motion429"
HANDS = ART / "motion432"


def read(p):
    return json.loads(p.read_bytes())


def link(path, label):
    return '<a href="' + escape(path) + '">' + escape(label) + "</a>"


def rowdata():
    with (SRC / "all-actions.csv").open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    candidates = {r["clip"]: r for r in read(HANDS / "trial.json")}
    require(
        len(candidates) == 93
        and len({r["clip"] for r in records}) == len(records) == 213,
        "scope changed",
    )
    require(read(HANDS / "skin/summary.json")["samples"] == 930, "sample evidence")
    bow = read(ART / "motion439/observations.json")["events"]
    require(
        len(bow) == 4 and set(bow).issubset({r["clip"] for r in records}),
        "bow observations",
    )
    with (ART / "motion440/free46.csv").open(encoding="utf-8-sig") as f:
        trace = {r["clip"]: r for r in csv.DictReader(f)}
    require(len(trace) == 46, "free provenance")
    require(read(HANDS / "capture/progress.json")["done"], "incomplete comparison")
    with (ART / "motion442/wrist432.csv").open() as f:
        wrists = list(csv.DictReader(f))
    with (ART / "motion442/wrist445.csv").open() as f:
        active = list(csv.DictReader(f))
    require(
        len(active) == len(wrists) == 186 and sum(int(r["n"]) for r in active) == 8298,
        "wrist scope",
    )
    with (ART / "motion459/matrix.csv").open() as f:
        life = list(csv.DictReader(f))
    with (ART / "motion463/facing.csv").open() as f:
        facing = list(csv.DictReader(f))
    pickup = {
        "chr_" + s
        for s in [
            "coop_pass_drink_a",
            "coop_pass_drink_b",
            "pickup_kneeling",
            "pickup_table",
            "putdown",
            "interact_pickup",
        ]
    }
    with (ART / "motion444/matrix.csv").open() as f:
        shield = {r["clip"]: r for r in csv.DictReader(f)}
    ranged = read(ART / "motion447/windows.json")["events"]
    require(len(shield) == 14 and len(ranged) == 4, "observations")
    fishing = read(ART / "motion451/observations.json")["events"]
    require(len(fishing) == 4, "fishing")
    with (palms.OUT / "facing.csv").open() as f:
        guided = list(csv.DictReader(f))
    with (ART / "motion442/wrist475.csv").open() as f:
        angles475 = list(csv.DictReader(f))
    mounted = {r["clip"]: r for r in read(palms.OUT / "mounted.json")}
    require(len(mounted) == len(palms.NAMES) == 5, "palm trials")
    with (ART / "motion486/matrix.csv").open(encoding="utf-8-sig") as f:
        heavy = {r["clip"]: r for r in csv.DictReader(f)}
    with (ART / "motion503/matrix.csv").open(encoding="utf-8-sig") as f:
        spears = {r["clip"]: r for r in csv.DictReader(f)}
    require(
        len(spears) == 6 and sum(int(x["all_samples"]) for x in spears.values()) == 79,
        "spears",
    )
    with (ART / "motion514/matrix.csv").open(encoding="utf-8-sig") as f:
        hatchets = list(csv.DictReader(f))
    with (ART / "motion550/matrix.csv").open(encoding="utf-8-sig") as f:
        staff550 = {r["clip"]: r for r in csv.DictReader(f)}
    with (ART / "motion561/matrix.csv").open(encoding="utf-8-sig") as f:
        defense = list(csv.DictReader(f))
    require(len(defense) == 12, "defensive modes")
    require(len(staff550) == 4, "staff")
    with (ART / "motion531/matrix.csv").open(encoding="utf-8-sig") as f:
        throws = {r["clip"]: r for r in csv.DictReader(f)}
    require(
        len(throws) == 6 and sum(int(x["all_samples"]) for x in throws.values()) == 91,
        "throw matrix",
    )
    with (ART / "motion519/matrix.csv").open(encoding="utf-8-sig") as f:
        items519 = {r["clip"]: r for r in csv.DictReader(f)}
    require(
        len(hatchets) == 20
        and len({x["clip"] for x in hatchets}) == 5
        and len(items519) == 7,
        "observation matrix",
    )
    require(
        len(heavy) == 10 and sum(int(x["samples"]) for x in heavy.values()) == 60,
        "great weapons",
    )
    for row in records:
        k = row["clip"]
        before = row["batch"] == "428"
        item = dict(
            clip=k,
            task=row["task"],
            batch=row["batch"],
            route=row["route"],
            mode=row["hand_by_mode"],
            source=row["source"],
            trace=row["original_take"],
            license=row["license"],
            reference=row["reference"],
            study="pending",
            observed="none",
            design="none",
            local_visual="open",
            dressed="open",
            game="open",
            notes="",
            preview="",
            image="",
            secondary="",
            body_trace="",
            wrist_step="",
            wrist_bend="",
            extras="",
            step432="",
            bend432="",
            facing445="",
            facing475="",
            step475="",
            bend475="",
            anchor_delta_mm="",
        )
        if k in trace:
            r = trace[k]
            item.update(
                body_trace=r["status"],
                trace=r["local_asset"]
                or r["library_action"]
                or r["profile_cmu"]
                or r["status"],
                license=r["terms_record"] or "unknown",
            )
            item["source"] += " · " + item["trace"]
        if k in candidates:
            require((HANDS / "skin/views" / (k + ".jpg")).is_file(), k)
            item.update(
                study="445",
                design="bare only",
                local_visual="sampled",
                notes="空手五指與前臂已看過，待穿衣複核",
                image="../motion432/skin/views/" + k + ".jpg",
            )
            if candidates[k]["group"] == "fist":
                item["notes"] = "空拳已看過，指根有局部摺疊。拳刃另做"
            if k in ("chr_command_overload", "chr_pet_xs"):
                item["notes"] = "校正肘軸後掌向改變，需核對作用方向"
            if k in ("chr_emote_greet", "chr_emote_no", "chr_ledge_climb_up"):
                item["notes"] = "深屈肘有局部折疊，待目標複核"
            if k in ("chr_ledge_hang", "chr_vault_obstacle"):
                item["notes"] = "手掌與實際支撐物接觸待核對"
            if k == "chr_dodge_miss":
                item["notes"] = "右臂局部單步轉角大，需連續重播"
            past = [r for r in wrists if r["clip"] == k]
            angles = [r for r in active if r["clip"] == k]
            item.update(
                step432=max(float(r["live_step"]) for r in past),
                bend432=max(float(r["live_bend"]) for r in past),
                facing445=" | ".join(
                    r["side"] + " " + r["facing"] + " " + r["median_deg"] + "°"
                    for r in facing
                    if r["clip"] == k
                ),
            )
            require(len(angles) == 2, k)
            item.update(
                secondary="../motion432/views/" + k + ".jpg",
                dressed="sampled 432 and 445",
                wrist_step=max(float(r["live_step"]) for r in angles),
                wrist_bend=max(float(r["live_bend"]) for r in angles),
            )
            item["notes"] = item["notes"].replace("待穿衣複核", "432 與 445 穿衣已抽查")
            if k in (
                "chr_recall",
                "chr_summon",
                "chr_climb_idle",
                "chr_climb_move",
                "chr_revive_ally",
            ):
                item["extras"] = {
                    "chr_climb_idle": "ClimbingPiton",
                    "chr_climb_move": "ClimbingPiton",
                    "chr_revive_ally": "FieldBandage / HealingBalmJar / ReviveBrazier",
                }.get(k, "CaptureCard / CaptureBead / CaptureCube")
                item["notes"] += "。持具分支待補 " + item["extras"]
            if k == "chr_summon":
                item["notes"] += "。右手近髮飾，需局部接觸複查"
            item["notes"] += (
                f"。腕部最大單步 {item['step432']:.1f}° → {item['wrist_step']:.1f}°，445 最大彎角 {item['wrist_bend']:.1f}°"
            )
            if item["wrist_bend"] > 40:
                item["notes"] += "。深彎處待核"
            if k in (
                "chr_command_overload",
                "chr_pet_xs",
                "chr_sup_ally",
                "chr_sup_self",
            ):
                item["notes"] += "。掌向與預設提示夾角需配合實際目標核對"
            if k in ("chr_turn90_l", "chr_turn90_r", "chr_turn180_l", "chr_turn180_r"):
                item["notes"] += "。主版本朝向變化不明顯，核對遊戲端根節點"
            if k.startswith("chr_sit_chair"):
                item["notes"] += "。椅面與手掌接觸待驗"
            if k in palms.NAMES:
                cue = [r for r in guided if r["clip"] == k]
                w = [r for r in angles475 if r["clip"] == k]
                anchor = mounted[k]["anchor_mm"]
                item.update(
                    study="475",
                    dressed="sampled 432 445 475",
                    facing475=" | ".join(
                        r["side"] + " " + r["facing"] + " " + r["median_deg"] + "°"
                        for r in cue
                    ),
                    step475=max(float(r["live_step"]) for r in w),
                    bend475=max(float(r["live_bend"]) for r in w),
                    anchor_delta_mm=anchor,
                )
                item["notes"] += (
                    f"。475 掌向中位偏差 左 {cue[0]['median_deg']}°、右 {cue[1]['median_deg']}°。避碰後手臂位置差 {anchor:.1f} mm"
                )
                item["notes"] += (
                    "。"
                    + {
                        "chr_pet_xs": "缺寵物，手指近腰飾",
                        "chr_command_overload": "手臂靠近臉，待驗髮絲",
                        "chr_command_recall": "右手掠過側髮，待驗",
                        "chr_sup_self": "掌面靠胸帶，待查接觸",
                        "chr_sup_ally": "缺隊友目標",
                    }[k]
                )
        elif k == "chr_gather_chop":
            item.update(
                study="438",
                observed="partial skeleton + axe markers",
                design="new full body",
                local_visual="sampled",
                dressed="review",
                reference="../motion430/video/README.md",
                image="views/" + k + ".jpg",
                notes="第 23 步斧刃接觸立木，穿衣髮飾複核通過。手套拇指和動作銜接仍待查",
            )
        elif k == "chr_perfect_block":
            item.update(
                study="438",
                observed="partial segments + shield markers",
                design="one_hand_shield only",
                local_visual="sampled",
                dressed="revise",
                reference="../motion431/video/README.md",
                image="views/" + k + ".jpg",
                notes="劍盾第 6 幀前送。手套拇指突起與盾面遮眼，其他武器模式另做",
            )
        elif k in dagger.LABELS:
            note = {
                dagger.IDLE: "短刃低位持握",
                dagger.BLOCK: "左手托右手架防",
                dagger.FRONT: "第 8 幀命中，第 14 幀再伸手無事件",
                dagger.SWEEP: "第 10 幀橫切",
                dagger.WAND: "第 11 幀杖尖出射",
            }[k] + "。右手試作，盾牌與其他武器另驗"
            item.update(
                study="605",
                reference="../motion590/matrix.csv",
                observed="partial projected segments",
                image="../motion605/views/" + k + ".jpg",
                design="right wand" if k == dagger.WAND else "right dagger",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in vessels.LABELS:
            note = {
                vessels.CARD: "第 12 幀雙指鬆開",
                vessels.BEAD: "第 15 幀低手拋出",
                vessels.CUBE: "第 18 幀旋鎖離手",
            }[k] + "。試播採替代件。遊戲需於離手時接管飛行"
            item.update(
                study="606",
                reference="../motion596/observations.csv",
                observed="partial projected segments",
                image="../motion606/views/" + k + ".jpg",
                design="throw " + k.split("_")[-1],
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in launcher.LABELS:
            note = {
                launcher.IDLE: "肩扛待機",
                launcher.LINE: "第 16 幀仰角 1°",
                launcher.CONE: "第 16 幀俯角 3°",
                launcher.ARC: "第 18 幀仰角 26°",
            }[k] + "。共用重弩重砲，肩托留服裝間距"
            item.update(
                study="609",
                reference="../motion603/matrix.csv",
                observed="partial projected segments",
                image="../motion609/views/" + k + ".jpg",
                design="shoulder launcher",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in twincast.LABELS:
            note = twincast.LABELS[k] + "。另一手保留武器，依指定出手側的發射點核對目標"
            item.update(
                study="612",
                reference="../motion608/observations.csv",
                observed="partial projected segments",
                image="../motion612/views/" + k + ".jpg",
                design="dual wand guns",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in twincut.LABELS:
            note = (
                twincut.LABELS[k]
                + "。兩手持刃"
                + ("，髖已含前進 435 mm" if "dash" in k else "")
            )
            item.update(
                study="613",
                reference="../motion607/matrix.csv",
                observed="partial projected segments",
                image="../motion613/views/" + k + ".jpg",
                design="dual daggers",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in glider.LABELS:
            note = "雙手懸吊滑翔，雙腿錯相擺動。握桿與吊索為檢查用，傘面與風場另驗"
            item.update(
                study="615",
                reference="../motion611/observations.json",
                observed="partial projected segments",
                image="../motion615/views/" + k + ".jpg",
                design="glide bar",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in maul.LABELS:
            note = {
                maul.FRONT: "重錘回程再過近身目標，僅判定一次",
                maul.SWEEP: "重錘第 14 幀橫掃",
                maul.BURST: "巨斧第 16 幀環掃，第 18 幀命中",
                maul.DASH: "重錘髖部前進 360 mm",
                maul.GROUND: "巨斧髖部前進 405 mm，刃離地 2.6 mm",
            }[k] + "。保留 120 Hz"
            item.update(
                study="618",
                reference="../motion610/matrix.csv",
                observed="partial projected segments",
                image="../motion618/views/" + k + ".jpg",
                design="two handed axe"
                if k in {maul.GROUND, maul.BURST}
                else "two handed hammer",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in focus619.LABELS:
            note = (
                focus619.LABELS[k]
                + "，雙手固定握杖。"
                + (
                    "第 16 幀引導後第 18 幀命中"
                    if k == focus619.BURST
                    else "從杖頂晶體出射"
                )
            )
            item.update(
                study="619",
                reference="../motion614/observations.csv",
                observed="partial projected segments",
                image="../motion619/views/" + k + ".jpg",
                design="two handed staff focus",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in riders.LABELS:
            note = (
                "坐姿取自奔跑減速片段，呼吸週期自行設計"
                if k == riders.IDLE
                else "雙手握鞍，腳踝隨馬鐙移動。前進由坐騎控制"
            ) + "。測試鞍架，待實際坐騎驗證"
            item.update(
                study="622",
                reference="../motion617/observations.json",
                observed="partial projected segments",
                image="../motion622/views/" + k + ".jpg",
                design="pommel frame",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in beltknife.LABELS:
            note = (
                "右手拔左腰短刀，第 6 幀握緊，第 11 幀出鞘"
                if k == beltknife.DRAW
                else "第 5 幀對準鞘口，第 11 幀歸位"
            )
            item.update(
                study="623",
                reference="../motion616/landmarks.json",
                observed="partial projected segments",
                image="../motion623/views/" + k + ".jpg",
                design="belt knife",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k == sickles.CHAIN:
            note = "第 16 幀左手出鏈，右手持鐮，24 節連接分銅"
            item.update(
                study="627",
                reference="../motion620/matrix.csv",
                observed="partial projected segments",
                image="../motion627/views/" + k + ".jpg",
                design="chain and sickle",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in tube628.LABELS:
            note = "右手持管，原片手肘與五指不可見，依體型重建。" + (
                "第 14 幀僅飛箭出管" if k == tube628.SHOT else "胸前低持"
            )
            item.update(
                study="628",
                reference="../motion621/README.md",
                observed="partial projected segments",
                image="../motion628/views/" + k + ".jpg",
                design="blowgun",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in reap632.LABELS:
            note = "第 17 幀內刃命中，重解收勢左上臂，保留 120 Hz"
            item.update(
                study="632",
                reference="../motion631/landmarks.json",
                observed="partial projected segments",
                image="../motion632/views/" + k + ".jpg",
                design="two handed scythe",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in lines633.LABELS:
            note = (
                "第 22 幀放出石子，保留雙繩與皮袋"
                if k == lines633.SLING
                else "第 10 幀開始回拉，雙手握持。橘色標記為目標，不含敵人反應"
            )
            item.update(
                study="633",
                reference="../motion531/landmarks.json",
                observed="partial projected segments",
                image="../motion633/views/" + k + ".jpg",
                design="hand sling" if k == lines633.SLING else "harpoon gun",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in bigblade.LABELS:
            note = (
                "雙手高位待機，需確認與起步銜接"
                if k == bigblade.IDLE
                else "第 14 步重劈，向前 334 mm 已含於髖位移。保留 120 Hz，收刀避開測試球"
            )
            item.update(
                study="601",
                reference="../motion588/matrix.csv",
                observed="partial projected segments",
                image="../motion601/views/" + k + ".jpg",
                design="two handed greatsword",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in raised.LABELS:
            note = (
                "長槍握距 320 mm，槍尖朝角色左下。部分指尖離桿 2.66 mm，需再查手套"
                if k == raised.POLE
                else "雙刃斧迎向前方，無反擊。只取得截擊段，未取得重錘版架防"
            )
            item.update(
                study="585",
                reference="../motion"
                + ("578" if k == raised.POLE else "583")
                + "/README.md",
                observed="partial projected segments",
                image="../motion585/views/" + k + ".jpg",
                design="two handed spear guard"
                if k == raised.POLE
                else "two handed greataxe guard",
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k == flag.KEY:
            item.update(
                study="594",
                reference="../motion581/README.md",
                observed="partial projected segments",
                image="../motion594/views/" + k + ".jpg",
                design="equipped banner",
                local_visual="sampled",
                dressed="review",
                notes="第 20 步頓地，第 28 步展開。雙手保留一面旗。正面展開時露臉，右側與右前 45° 仍遮臉，35 步未檢出動態頭髮穿旗",
            )
        elif k == ground.TRAP:
            item.update(
                study="582",
                reference="../motion568/README.md",
                observed="partial real-world projection",
                image="../motion582/views/" + k + ".jpg",
                design="two hand ground placement",
                local_visual="sampled",
                dressed="review",
                notes="生活技能。實拍雙手放物供參考，陷阱另加左右握柄。第 20 步觸地，第 22 步開始鬆手並對應特效時間。未測特效與回收",
            )
        elif k == ground.IDLE:
            item.update(
                study="582",
                reference="../motion486/matrix.csv",
                observed="partial projected segments",
                image="../motion582/views/" + k + ".jpg",
                design="two hand hammer",
                local_visual="sampled",
                dressed="review",
                notes="重錘雙手握距 194 mm，237 個鍵位受測。握區重新定位，循環和軀幹支撐為原創。巨斧另驗",
            )
        elif k in advance.LABELS:
            item.update(
                study="560",
                reference="../motion553/README.md",
                observed="partial projected segments",
                image="../motion560/views/" + k + ".jpg",
                design="guarded thrust only",
                local_visual="sampled",
                dressed="review",
                notes="左盾維持朝前並保護胸前，右劍直刺。"
                + (
                    "跨步 40 公分，第 11 幀命中"
                    if k == advance.DASH
                    else "定點第 10 幀命中"
                ),
            )
        elif k == cast.KEY:
            item.update(
                study="638",
                reference="../motion551/README.md",
                observed="native cast",
                image="../motion638/views/" + k + ".jpg",
                design="bare field cast",
                local_visual="sampled",
                dressed="review",
                notes="沿用 428，左上臂避膝、垂直貼地，腕部軸轉移到前臂，十指原樣。第 30 幀地面事件，最後一鍵高度為估算。",
            )
        elif k in magic.LABELS:
            suffix = {
                magic.IDLE: "待機雙手斜握",
                magic.LINE: "第 14 步直射",
                magic.CONE: "第 14 步扇形，橫掃角另驗範圍",
                magic.ARC: "第 18 步上拋，須保留 120 Hz 軌跡",
            }[k]
            item.update(
                study="572",
                reference="../motion550/matrix.csv",
                observed="partial projected segments",
                image="../motion572/views/" + k + ".jpg",
                design="two-hand staff",
                local_visual="sampled",
                dressed="review",
                notes=suffix
                + "。雙手間距約 274 mm，已核對杖頭朝向。手部遮擋與實際技能命中另驗",
            )
        elif k in staff550:
            g = staff550[k]
            item.update(
                study="550",
                reference="../motion550/matrix.csv",
                observed="partial projected segments",
                notes=f"{g['all_samples']} 幀標記，{g['grade']} 級。掌指、深度與雙手握距仍需新設計",
            )
        elif k == swing.KEY:
            item.update(
                study="587",
                reference="../motion578/README.md",
                observed="partial projected segments",
                image="../motion587/views/" + k + ".jpg",
                design="sword one_hand_shield only",
                local_visual="sampled",
                dressed="review",
                notes="右劍向左高位橫切，左盾護胸。第 12 步對準設計目標，影片未見實際受擊對象",
            )
        elif k in blade.LABELS:
            note = {
                blade.DASH: "第 11 幀劍尖向前上，跨步 44 公分",
                blade.BLOCK: "第 10–19 幀在正前方架盾",
                blade.IDLE: "劍尖斜上，持盾警戒",
            }[k]
            item.update(
                study="548",
                reference="../motion543/README.md",
                observed="partial projected segments",
                image="../motion548/views/" + k + ".jpg",
                design="sword one_hand_shield only",
                local_visual="sampled",
                dressed="review",
                notes="右劍左盾，" + note + "。雙持另驗",
            )
        elif k in boom.LABELS:
            note = "第 10 幀離手" if k == boom.CAST else "第 6 幀接握，第 8 幀解鎖"
            item.update(
                study="546",
                reference="../motion531/matrix.csv",
                observed="partial projected segments",
                image="../motion546/views/" + k + ".jpg",
                design="right boomerang",
                local_visual="sampled",
                dressed="review",
                notes="右手回力鏢，"
                + note
                + "。投出與接回成對，使用 120 Hz 軌跡，單段循環會跳接",
            )
        elif k == book.KEY:
            item.update(
                study="547",
                reference="../motion519/README.md",
                observed="partial projected segments",
                image="../motion547/views/" + k + ".jpg",
                design="turn one page",
                local_visual="sampled",
                dressed="review",
                notes="攤開手冊，左手托著，右食指在第 18–31 幀帶動紙頁。未含闔書展開",
            )
        elif k in bow:
            study = bow[k]
            first, last = study["window"]
            item.update(
                study="446",
                dressed="sampled",
                design="new full body",
                local_visual="sampled",
                observed="partial projected segments",
                reference="../motion439/observations.json",
                notes=f"薩爾達影片第 {first}–{last} 幀，已重設全身，穿衣四視圖已抽查。袖口、弓弦與遊戲發射仍需複核",
            )
            if (arrows.OUT / "views" / (k + ".jpg")).exists():
                item["image"] = "../motion446/views/" + k + ".jpg"
        elif k == "chr_gather_dig":
            item.update(
                study="441",
                design="new full body",
                local_visual="sampled",
                dressed="review",
                image="../motion441/views/" + k + ".jpg",
                observed="partial skeleton + spade markers",
                reference="../motion434/README.md",
                notes="341 幀實拍，171 姿勢。靴底踏板交接處重疊約 1.9 mm，左肘與回復仍待複查",
            )
        elif k in ranged:
            item.update(
                study="450",
                design="bow only",
                local_visual="sampled",
                dressed="sampled",
                observed="partial projected segments",
                reference="../motion448/body/README.md",
                image="../motion450/views/" + k + ".jpg",
                notes="既有持弓分支，原時長與事件。弩另做",
            )
            if k == "chr_atk_bow_cone":
                item["notes"] += "。單箭引導，離弦散射待遊戲端驗證"
            if k == "chr_atk_bow_arc":
                item["notes"] += "。仰角約 46°，落點需實際彈道"
        elif k in ("chr_atk_sword_1h_front", "chr_atk_sword_1h_sweep"):
            event = 10 if k.endswith("front") else 12
            item.update(
                study="452",
                design="one_hand_shield only",
                local_visual="sampled",
                dressed="sampled",
                observed="partial projected segments",
                reference="../motion444/README.md",
                image="../motion452/views/" + k + ".jpg",
                notes=f"普通斬擊第 {event} 幀。迎刃方向已測，頭髮與手套另驗",
            )
        elif k == "chr_shield_break":
            item.update(
                study="457",
                design="left shield only",
                local_visual="sampled",
                dressed="sampled",
                observed="partial projected segments",
                reference="../motion454/README.md",
                image="../motion457/views/" + k + ".jpg",
                notes="第 8 幀卸左盾，右手空手。遊戲裝備狀態與碎片待核",
            )
        elif k in fishing:
            item.update(
                study="458",
                design="rod only",
                observed="partial manual landmarks",
                reference="../motion455/body/README.md",
                image="../motion458/views/" + k + ".jpg",
                local_visual="sampled",
                dressed="sampled",
                notes={
                    "chr_fish_cast": "第 16 幀放線",
                    "chr_fish_wait": "右手持竿，左手放鬆",
                    "chr_fish_reel": "第 20 幀收線，左手握竿尾，捲線器自行轉動，缺手指搖柄",
                    "chr_fish_catch": "第 14 幀出水，提魚與入袋銜接待測",
                }[k],
            )
        elif k in table_room.LABELS:
            item.update(
                study="466",
                observed="partial projected segments",
                design="handled cup only",
                reference="../motion456/observations.json",
                image="../motion466/views/" + k + ".jpg",
                local_visual="sampled",
                dressed="sampled",
                notes=(
                    "右手第 13 幀握緊，第 14 幀離桌"
                    if k.endswith("table")
                    else "第 23 幀落桌，第 27 幀後鬆手"
                )
                + "。左手近景部分被桌角遮住",
            )
        elif k in plant_room.LABELS:
            item.update(
                study="468",
                observed="partial manual landmarks",
                design="bottle only",
                reference="../motion465/README.md",
                image="../motion468/views/" + k + ".jpg",
                local_visual="sampled",
                dressed="sampled",
                notes="假設右手持瓶，第 57–86 幀出水，71–99 幀抵達土面。澆水壺握法未確定",
            )
        elif k in floor_room.LABELS:
            item.update(
                study="469",
                observed="partial projected segments",
                design="one hand pickup",
                reference="../motion456/observations.json",
                image="../motion469/views/" + k + ".jpg",
                local_visual="sampled",
                dressed="review",
                notes=(
                    "黑帽加提把作測試件，外形與原片不同。左手靠近靴子，待核手套接觸。袖擺低於地面約 64 mm"
                    if k.endswith("pickup")
                    else "右膝近地，未確認承重。第 29 幀握緊，物件低於假定地面 0.018 mm。袖擺低於地面約 160 mm"
                ),
            )
        elif k in pair_room.LABELS:
            item.update(
                study="470",
                observed="partial projected segments",
                design="two actors one cup",
                reference="../motion467/README.md",
                image="../motion470/views/" + k + ".jpg",
                local_visual="sampled",
                dressed="review",
                notes=("右手托杯底" if k.endswith("_a") else "右手接杯把")
                + "，第 111–123 幀共持。實拍坐姿改為站姿，站距 79 公分。對手髮色與動態待複核",
            )
        elif k in seed_room.LABELS:
            item.update(
                study="476",
                observed="partial manual landmarks",
                design="one seed",
                reference="../motion472/body/events.json",
                image="../motion476/views/" + k + ".jpg",
                local_visual="sampled",
                dressed="review",
                notes="右手第 37 幀鬆手，41 幀落土，47–53 幀覆土。起身為另行設計。袖擺低於地面約 128 mm，靴底約 29 mm",
            )
        elif k in mining.LABELS:
            item.update(
                study="496",
                observed="partial projected segments",
                reference="../motion487/observations.json",
                image="../motion496/views/" + k + ".jpg",
                design="two hand pickaxe",
                local_visual="sampled",
                dressed="review",
                notes="第 16 幀命中礦台。保留 36 個遊戲鍵，細分至 141 鍵以維持雙手貼柄。待驗手套和礦渣事件",
            )
        elif k == harvest.KEY:
            item.update(
                study="518",
                observed="partial manual landmarks",
                reference="../motion511/observations.json",
                image="../motion518/views/" + k + ".jpg",
                design="right hand berry pinch",
                local_visual="sampled",
                dressed="review",
                notes="三段實拍與指間近照。右拇指和食指捏果，第 22 幀摘離枝梗，起身仍持果。背包入庫待接",
            )
        elif k == kitchen.KEY:
            item.update(
                study="508",
                observed="partial manual landmarks",
                reference="../motion487/observations.json",
                image="../motion508/views/" + k + ".jpg",
                design="camp ingredient toss",
                local_visual="sampled",
                dressed="review",
                notes="已燃火的鍋。第 15 幀雙手放料，第 30 幀入湯。生火與翻炒另需對應觀測，濺水特效待接",
            )
        elif k == "chr_craft_forge":
            item.update(
                study="501",
                observed="partial manual landmarks",
                reference="../motion487/observations.json",
                image="../motion501/views/" + k + ".jpg",
                design="smith hammer and tongs",
                local_visual="sampled",
                dressed="review",
                notes="左手夾坯、右手落錘。第 18 幀接觸，工具跟隨兩手，189 鍵。遊戲資料缺左手道具掛點，尚未接上特效",
            )
        elif k in hammers.LABELS:
            note = (
                "第 16 幀下砸。舊 499 第 8、9 幀錘柄穿髮，510 重設抬錘弧線後未再檢出。左腋保留局部摺疊"
                if k == hammers.HAMMER
                else "第 18 幀向角色左方橫掃，新的軀幹與上臂路徑。單次橫掃"
            )
            item.update(
                study="510",
                reference="../motion486/matrix.csv",
                observed="partial projected segments",
                image="../motion510/views/" + k + ".jpg",
                design="two hand hammer",
                local_visual="sampled",
                dressed="review",
                notes=note + "。巨斧另驗，手套修正見 522 對照",
            )
        elif k in pole.LABELS:
            mode, note = {
                "chr_atk_spear_2h_front": (
                    "spear thrust",
                    "第 12 幀刺向前方，雙腳支撐",
                ),
                "chr_atk_spear_2h_sweep": (
                    "spear sweep",
                    "第 14 幀橫掃，槍與四片袖擺未檢出交叉，髖部衣料待核",
                ),
                "chr_atk_spear_2h_ranged": (
                    "spear energy only",
                    "第 14 幀由槍尖朝前上投射。雙手持槍，標槍離手另分，遊戲特效尚未接線",
                ),
            }[k]
            item.update(
                study="516",
                reference="../motion503/matrix.csv",
                observed="partial projected segments",
                image="../motion516/views/" + k + ".jpg",
                design=mode,
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in travel.LABELS:
            item.update(
                study="529",
                reference="../motion503/matrix.csv",
                observed="partial projected segments",
                image="../motion529/views/" + k + ".jpg",
                design="spear dash" if k == travel.DASH else "spear ready",
                local_visual="sampled",
                dressed="review",
                notes="雙手持長槍。"
                + (
                    "向前移動 82 公分，第 12 幀刺出，遊戲端勿再加一次位移"
                    if k == travel.DASH
                    else "定點待機，雙腳著地"
                ),
            )
        elif k in chop.LABELS:
            item.update(
                study="542",
                reference="../motion535/README.md",
                observed="partial projected segments",
                image="../motion542/views/" + k + ".jpg",
                design="axe one_hand_shield only",
                local_visual="sampled",
                dressed="review",
                notes="右斧左盾，"
                + ("跨步前進 50 公分" if k == chop.DASH else "定點正劈")
                + "，第 12 幀命中。分段影像重組，雙持與單手錘另驗",
            )
        elif k in axes.LABELS:
            note = {
                axes.SWEEP: "第 14 幀橫切",
                axes.BLOCK: "第 10–19 幀正面架盾",
                axes.IDLE: "低位待機",
            }[k]
            item.update(
                study="530",
                reference="../motion514/matrix.csv",
                observed="partial projected segments",
                image="../motion530/views/" + k + ".jpg",
                design="axe one_hand_shield only",
                local_visual="sampled",
                dressed="review",
                notes="右斧左盾，" + note + "。雙持與單手錘仍待分開設計",
            )
        elif k == drink.KEY:
            item.update(
                study="532",
                reference="../motion519/README.md",
                observed="partial projected segments",
                image="../motion532/views/" + k + ".jpg",
                design="drink from bottle",
                local_visual="sampled",
                dressed="review",
                notes="右手持瓶，第 18–31 幀靠唇，效果時點在第 24 幀。只涵蓋飲用",
            )
        elif k == feed.KEY:
            item.update(
                study="541",
                reference="../motion519/README.md",
                observed="partial projected segments",
                image="../motion541/views/" + k + ".jpg",
                design="feed a stone companion",
                local_visual="sampled",
                dressed="review",
                notes="靜態石系宙獸。第 20 幀送達可見嘴部並交付，原掛點偏高 15 公分。人物交付、咀嚼另驗",
            )
        elif k in throws:
            g = throws[k]
            note = (
                "接掌遮擋"
                if "boomerang" in k
                else (
                    "只有甩轉，缺離手"
                    if "sling" in k
                    else (
                        "缺雙手持槍"
                        if "harpoon" in k
                        else "只供方位比對，缺可靠人體關節"
                    )
                )
            )
            item.update(
                study="531",
                reference="../motion531/matrix.csv",
                observed="partial projected segments"
                if "blowgun" not in k
                else "orientation only",
                notes=f"{g['all_samples']} 幀，事件適配 {g['grade']} 級。" + note,
            )
        elif k == pouch.KEY:
            item.update(
                study="580",
                reference="../motion558/README.md",
                observed="partial projected segments",
                image="../motion580/original/views/" + k + ".jpg",
                design="right side pocket only",
                local_visual="sampled",
                dressed="review",
                notes="第 10 至 50 步右手提側袋、左手翻蓋。僅檢查表層，完整卸包、背帶與深層翻找待補",
            )
        elif k in items519:
            g = items519[k]
            note = {
                "chr_item_use_self": "飲用參考，尚未套用",
                "chr_item_use_other": "取材餵食，需另辨人物使用",
                "chr_backpack_open": "取下與翻找，缺重新背好",
                "chr_handbook_open": "翻頁觀測，低頭與持書待重建",
                "chr_field_deploy": "空手施放參考，道具版本另驗",
                "chr_sup_war_banner_plant": "缺雙手握桿和插地",
                "chr_trap_place": "回收參考，缺正向放置",
            }[k]
            item.update(
                study="519",
                reference="../motion519/README.md",
                observed="partial projected segments",
                notes=f"{g['all_samples']} 幀，事件適配 {g['grade']} 級。" + note,
            )
        elif k in {r["clip"] for r in hatchets}:
            rows514 = [row514 for row514 in hatchets if row514["clip"] == k]
            note = "、".join(
                ("持盾" if x["mode"] == "one_hand_shield" else "雙持") + x["grade"]
                for x in rows514
                if x["gear"] == "axe"
            )
            item.update(
                study="514",
                reference="../motion514/matrix.csv",
                observed="partial projected segments",
                notes="單手斧 " + note + "。C 級只供比對，GAP 缺參考。單手錘缺對應骨架",
            )
        elif k in spears:
            g = spears[k]
            note = {
                "A": "對應能量投射，標槍離手另分",
                "B": "方向與階段可見，仍缺完整深度與握持",
                "C": "僅能觀測反制，尚缺持續格擋",
            }[g["grade"]]
            item.update(
                study="503",
                reference="../motion503/matrix.csv",
                observed="partial projected segments",
                notes=f"{g['all_samples']} 幀，事件適配 {g['grade']} 級。" + note,
            )
        elif k in weapons.LABELS:
            mode, note = {
                "chr_atk_sword_2h_front": (
                    "greatsword chop",
                    "第 14 幀縱劈，目標在正前方",
                ),
                "chr_atk_sword_2h_sweep": (
                    "greatsword sweep",
                    "第 16 幀橫掃。原片為空揮，目標為設計值",
                ),
                "chr_wpn_sword_2h_block": (
                    "greatsword guard",
                    "左手抵住劍身平面，右手握柄。尚未驗證受擊過渡",
                ),
            }[k]
            item.update(
                study="499",
                reference="../motion486/matrix.csv",
                observed="partial projected segments",
                image="../motion499/views/" + k + ".jpg",
                design=mode,
                local_visual="sampled",
                dressed="review",
                notes=note,
            )
        elif k in heavy:
            g = heavy[k]
            item.update(
                study="486",
                reference="../motion486/matrix.csv",
                notes={
                    "A": "有對應動作事件，深度與握持待重建",
                    "B": "局部事件證據，待核目標或完整循環",
                    "C": "只見部分輪廓或相位，需要補拍攝角度",
                    "GAP": "未找到對應的雙手架撐，需另找影片",
                }[g["grade"]],
            )
            if g["grade"] != "GAP":
                item.update(observed="partial projected segments")
                item["notes"] += f"。{g['samples']} 幀，事件適配 {g['grade']} 級"
            if "axe_hammer" in k:
                item["notes"] += "。錘與斧分支另分"

        elif k in last_room.LABELS:
            source, mode, note = {
                "chr_reload_2h": (
                    "478",
                    "heavy crossbow only",
                    "取材魔物獵人兩段影片，23 個手標幀。專案虛構重弩等比縮至 78%，重做握區。暫無裝填物或事件，需確認實際用途",
                ),
                "chr_craft_mix_alchemy": (
                    "479",
                    "cauldron only",
                    "上下握桿攪拌三圈，右高左低，液面同向。手套仍待近距離驗證",
                ),
                "chr_cook_chop_prep": (
                    "477",
                    "chef knife only",
                    "五次落刀，食材預設分片。左手另看 490 俯視，右袖與桌縁待核",
                ),
            }[k]
            item.update(
                study="484",
                observed="partial manual landmarks",
                reference="../motion" + source + "/README.md",
                image="../motion484/views/" + k + ".jpg",
                design=mode,
                dressed="review",
                local_visual="sampled",
                notes=note,
            )
            if k == last_room.CUT:
                item["extras"] = "../motion490/chr_cook_chop_prep0.jpg"
        elif k in pickup:
            item.update(
                study="456",
                observed="partial video landmarks",
                reference="../motion456/observations.json",
                notes="取放及交接影片已定位，遮蔽部位與接觸待核",
            )
        elif any(r["clip"] == k for r in life):
            sample = [r for r in life if r["clip"] == k]
            item.update(
                study="459",
                observed="partial manual landmarks",
                reference="../motion459/README.md",
                notes=f"已觀測 {len(sample)} 個片段、{sum(int(r['sample_count']) for r in sample)} 幀。需重建遮蔽肢段與握持",
            )
        elif k in guard579.LABELS:
            g = next(
                x
                for x in defense
                if x["clip"] == k and x["grip_mode"] == "one_hand_shield"
            )
            note = {
                guard579.BLOCK: "站姿舉盾及復位",
                guard579.HIT: "第 2 步盾面特效，受擊期間維持遮胸",
                guard579.LOW: "屈膝低姿護胸",
                guard579.BREAK: "第 11 至 27 步失去完整掩護，右腳退步再復位",
            }[k]
            item.update(
                study="579",
                reference="../motion561/matrix.csv",
                observed="partial projected segments",
                image="../motion579/views/" + k + ".jpg",
                design="sword one_hand_shield only",
                local_visual="sampled",
                dressed="review",
                notes=g["source"]
                + " 局部觀測 "
                + g["confidence"]
                + "。"
                + note
                + "。雙持和雙手武器另驗",
            )
        elif any(x["clip"] == k for x in defense):
            modes = {
                "one_hand_shield": "持盾",
                "two_handed": "雙手武器",
                "dual_wield": "雙持",
            }
            item.update(
                study="561",
                reference="../motion561/matrix.csv",
                observed="partial projected segments",
                notes="、".join(
                    modes[x["grip_mode"]]
                    + (
                        "待補"
                        if x["status"] == "open"
                        else "局部觀測 " + x["confidence"]
                    )
                    for x in defense
                    if x["clip"] == k
                ),
            )
        elif k in shield and shield[k]["status"] != "open":
            g = shield[k]
            item.update(
                study="444",
                observed="partial " + g["status"],
                reference="../motion444/matrix.csv",
                notes={
                    "event complete": "完整攻擊事件，遮蔽部位待重建",
                    "entry and impact": "起步與碰撞可見，缺獨立收招",
                    "brief stance": "短暫站姿，缺待機循環",
                    "partial": "承擊時靴子未入鏡",
                    "event only": "確定盾破時間，衝擊遮蔽身體",
                }[g["status"]]
                + "。影片幀 "
                + g["sample_frames_30hz"],
            )
        elif k in shield:
            item["notes"] = "已排除不符動作的片段，仍需對應影片"
        elif row["reference_status"] == "partial arms only":
            item.update(
                observed="partial arms only", notes="只有局部手臂，需補拍攝視角"
            )
        elif before:
            item["notes"] = "持具或情境待確認，舊姿勢不當新來源"
        else:
            item["notes"] = "待取得對應影片骨架"
        item.update(digit_steps="", digit_fold_steps="", digit_contact="")
        if k in climb.NAMES:
            item.update(
                study="641",
                notes="沿用 428 腿部與時序，485 v4 重新校準雙臂。445 有 20 幀、32 筆手臂接觸，本版 104 步九組交叉為零。須由場景提供上升位移與平台支撐。",
                dressed="review",
                wrist_step="",
                wrist_bend="",
            )
        if k == reject.KEY:
            item.update(
                study="566",
                image="../motion566/views/" + k + ".jpg",
                notes="保留 445 腕指，左上臂在兩段交疊時最多轉開 4°。111 步未檢出手掌與前臂對軀幹等九組交叉",
                dressed="sampled 566",
            )
        if item["design"] in ("bare only", "bare field cast"):
            item["image"] = "../motion" + item["study"] + "/views/" + k + ".jpg"
            require((ART / "motion438" / item["image"]).is_file(), k + " image")
            if k in ("chr_turn180_l", "chr_turn180_r", "chr_turn90_l", "chr_turn90_r"):
                item["notes"] += (
                    "。原版以跨步為主，需要遊戲控制朝向。含轉向的替代版請見 chr_turn_left 或 chr_turn_right 系列"
                )
            proof = read(
                ART
                / (
                    "motion641"
                    if k in climb.NAMES
                    else "motion638"
                    if k == cast.KEY
                    else "motion569"
                    if k == reject.KEY
                    else "motion502/pairs"
                )
                / (k + ".json")
            )
            rec = proof["summary"]
            require(
                rec["study"] == item["study"]
                and rec["clip"] == k
                and proof["receipt"]
                == sha256(
                    (
                        ART / ("motion" + rec["study"]) / "views" / (k + ".json")
                    ).read_bytes()
                ).hexdigest(),
                "finger receipt",
            )
            pairs = {
                pair
                for side in proof["hits"].values()
                for frame in side.values()
                for pair in frame
            }
            require(
                pairs
                <= {"Hand/MiddleProximal", "Hand/RingProximal", "Hand/LittleProximal"},
                "check new digit contacts",
            )
            require(
                bool(pairs) == (k in candidates and candidates[k]["group"] == "fist"),
                "fold scope",
            )
            item.update(
                digit_steps=rec["frames"],
                digit_fold_steps=rec["Left"] + rec["Right"],
                digit_contact="local MCP folds"
                if pairs
                else "no cross-digit or palm crossing detected",
            )
        if item["design"] != "none":
            room = {
                "641": climb,
                "633": lines633,
                "632": reap632,
                "628": tube628,
                "627": sickles,
                "623": beltknife,
                "622": riders,
                "619": focus619,
                "618": maul,
                "615": glider,
                "613": twincut,
                "612": twincast,
                "609": launcher,
                "606": vessels,
                "605": dagger,
                "601": bigblade,
                "587": swing,
                "594": flag,
                "585": raised,
                "582": ground,
                "579": guard579,
                "566": reject,
                "572": magic,
                "580": pouch,
                "560": advance,
                "638": cast,
                "548": blade,
                "547": book,
                "546": boom,
                "542": chop,
                "541": feed,
                "532": drink,
                "530": axes,
                "529": travel,
                "518": harvest,
                "516": pole,
                "510": hammers,
                "508": kitchen,
                "501": forge,
                "499": weapons,
                "496": mining,
                "484": last_room,
                "476": seed_room,
                "475": palms,
                "470": pair_room,
                "469": floor_room,
                "468": plant_room,
                "466": table_room,
                "458": fishing_room,
                "445": bare,
                "441": dig,
                "446": arrows,
                "450": ranged_room,
                "452": cut_room,
                "457": break_room,
            }.get(item["study"], trial)
            item["preview"] = (
                room.URL
                + room.ENTRY
                + "&"
                + urlencode(dict(gait=k[4:]))
                + ("&bare=1" if room in (bare, palms, reject, climb) else "")
            )
        if item["study"] == "638":
            item["applied_source"] = (
                item["source"] + "，左上臂與垂直支撐校正、前臂旋轉重分配"
            )
            item["applied_license"] = item["license"]
        elif k in climb.NAMES:
            item["applied_source"] = item["source"] + "，485 v4 雙臂與腕指校準"
            item["applied_license"] = item["license"]
        elif k == reject.KEY:
            item["applied_source"] = item["source"] + "，445 雙臂校準與 566 左上臂微調"
            item["applied_license"] = item["license"]
        elif item["design"] in ("none", "bare only"):
            item["applied_source"] = (
                item["source"]
                if before or item["design"] == "bare only"
                else "尚無試播骨架"
            )
            item["applied_license"] = (
                item["license"] if before or item["design"] == "bare only" else "n/a"
            )
        else:
            origin = {
                "633": (
                    "531 手甩投影 → 624"
                    if k == lines633.SLING
                    else "531 魚叉投影 → 625"
                ),
                "632": "620 大鐮投影 → 631",
                "628": "531 吹箭與 621 抬臂投影 → 621",
                "627": "620 鐮刀與鎖鏈投影 → 620",
                "623": "616 拔收刀投影 → 616",
                "622": "617 騎乘側面投影 → 617",
                "619": "614 長杖施法投影 → 614",
                "618": "610 雙手重武投影 → 610",
                "615": "611 滑翔側背投影 → 611",
                "613": "607 雙持斬擊投影 → 607",
                "612": "608 雙持投射投影 → 608",
                "609": "603 重弩投影 → 603",
                "606": "596 投擲投影 → 596",
                "605": "590 匕首與魔杖投影 → 590",
                "601": "588 大劍局部投影 → 588",
                "587": "578 持盾橫斬投影 → 578",
                "594": "581 軍旗增益投影 → 589",
                "585": (
                    "578 長槍架防投影 → 578"
                    if k == raised.POLE
                    else "583 雙手斧截擊投影 → 583"
                ),
                "582": (
                    "568 實拍放物投影 → 568"
                    if k == ground.TRAP
                    else "486 重錘局部投影 → 576"
                ),
                "579": "561 盾防分段投影 → 570",
                "572": "550 法杖動作投影 → 562 v2",
                "580": "519 取包與 558 歸位觀測 → 558",
                "560": "553 持盾刺擊投影 → 553",
                "548": "444 與 543 劍盾觀測 → 543",
                "547": "519 實拍翻書 → 539",
                "546": "531 薩爾達回力鏢投影 → 540",
                "542": "535 薩爾達與衝鋒分段觀測 → 535",
                "541": "519 餵食與退手觀測 → 534",
                "532": "519 實拍飲用標記 → 527",
                "530": "514 斧盾投影觀測 → 525",
                "529": "503 長槍投影觀測 → 524",
                "518": "511 低位採摘、拾取與 487 手指近拍 → 511",
                "516": "503 長槍投影觀測 → 512",
                "510": "486 重錘投影標記 → 506",
                "508": "487 薩爾達營火投料標記 → 505",
                "501": "487 實拍鍛造與 429 手臂觀測 → 497",
                "499": (
                    "486 錘擊關節標記 → 493"
                    if k == weapons.HAMMER
                    else "486 大劍關節標記 → 495"
                ),
                "496": "487 兩段採礦觀測 → 487 高密度雙手握持",
                "484": {
                    "chr_reload_2h": "473 重弩族投影標記 → 478",
                    "chr_craft_mix_alchemy": "459 薩爾達大鍋影片標記 → 479",
                    "chr_cook_chop_prep": "459 實拍切菜標記 → 477",
                }.get(k, ""),
                "476": "459 半跪、捏種與覆土影片標記 → 472",
                "470": "456 雙人交杯時相與共享杯心 → 467",
                "469": "456 低姿與拾取關節標記 → 462",
                "468": "459 持瓶倒水關節標記 → 465",
                "466": "456 桌面取放關節標記 → 462",
                "458": "451 釣魚逐格標記 → 455",
                "450": "447 既有持弓影片標記 → 448",
                "452": "444 劍盾分段觀測 → 449",
                "457": "454 盾破逐格標記 → 454",
                "446": "439 弓箭分段觀測 → 443",
                "441": "434 實拍鏟具與關節標記 → 434 v8",
                "438": "430 實拍斧頭與關節標記 → 437"
                if k == "chr_gather_chop"
                else "431 盾面與肢段標記 → 433 / 436",
            }
            item["applied_source"] = (
                "雨森 428 休止骨架 · " + origin[item["study"]] + " 全身重設計"
            )
            item["applied_license"] = "new trial, clearance unassessed"
        yield item


def write(*, data_only=False):
    items = list(rowdata())
    review.apply(items)

    def table(path):
        with (ART / path).open(encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    evidence = {row["clip"]: row for row in table("motion645/evidence.csv")}
    require(
        len(evidence) == 119
        and set(evidence)
        == {r["clip"] for r in items if not r["design"].startswith("bare")},
        "equipped reference scope",
    )
    supplemental = {}
    for n in (646, 647, 648, 649):
        path = f"motion{n}/observations.csv"
        if (ART / path).is_file() and (ART / f"motion{n}/README.md").is_file():
            for row in table(path):
                k = row["clip"]
                require(
                    k in evidence and evidence[k]["gap_27"] == "1", "supplement scope"
                )
                supplemental[k] = "../" + path
    for r in items:
        k = r["clip"]
        e = evidence.get(k, {})
        r.update(
            primary_evidence=e.get("tier", ""),
            primary_limit=e.get("limitations", ""),
            supplement=supplemental.get(k, ""),
            visual_notes="../motion639/visual.csv" if not e else "",
        )
        if r["study"] in ("641", "638"):
            report = "ledge_wrists" if r["study"] == "641" else "field_wrists"
            data = [
                x
                for x in table("motion635/" + report + ".csv")
                if x["study"] == r["study"] and x["clip"] == k
            ]
            require(len(data) == 2, "wrist audit")
            r["wrist_step"] = max(float(x["step_deg"]) for x in data)
            r["wrist_bend"] = max(float(x["bend_deg"]) for x in data)
    require(
        all(r["preview"] for r in items if r["batch"] != "428"),
        "missing expansion trial",
    )
    with (ROOT / "register.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(items[0]))
        writer.writeheader()
        writer.writerows(items)
    if data_only:
        return
    rows = []
    for r in sorted(
        items,
        key=lambda r: (
            {
                "633": 0,
                "632": 0,
                "628": 0,
                "627": 0,
                "623": 0,
                "622": 0,
                "619": 0,
                "618": 0,
                "615": 0,
                "613": 0,
                "612": 0,
                "609": 0,
                "606": 0,
                "605": 0,
                "601": 0,
                "587": 0,
                "594": 0,
                "585": 0,
                "582": 0,
                "579": 0,
                "572": 0,
                "566": 0,
                "580": 0,
                "560": 0,
                "638": 0,
                "548": 0,
                "547": 0,
                "546": 0,
                "542": 0,
                "541": 0,
                "532": 0,
                "530": 0,
                "529": 0,
                "518": 0,
                "516": 0,
                "510": 0,
                "508": 0,
                "501": 0,
                "499": 0,
                "496": 0,
                "484": 0,
                "476": 0,
                "470": 0,
                "469": 0,
                "468": 0,
                "466": 0,
                "458": 0,
                "452": 0,
                "457": 0,
                "450": 1,
                "438": 2,
                "441": 1,
                "446": 1,
                "445": 3,
            }.get(r["study"], 4),
            r["batch"] == "428",
            r["clip"],
        ),
    ):
        k = r["clip"]
        links = []
        if r["preview"]:
            links.append(
                link(
                    review.URL
                    + "&"
                    + urlencode(dict(gait=k[4:]))
                    + ("&bare=1" if r["design"] == "bare only" else ""),
                    f"{review.CURRENT} 試播",
                )
            )
            links.append(link(r["preview"], "原驗證版"))
        if k in glove.TESTS:
            links.append(link("../motion522/" + k + ".jpg", "手套前後"))
        if r["image"]:
            links.append(link(r["image"], "檢視圖"))
        for p, label in [
            ("motion445/focus/views/", "445 重點"),
            ("motion445/views/", "445 空手"),
        ]:
            if (ART / p / (k + ".jpg")).exists():
                links.append(link("../" + p + k + ".jpg", label))
        if r["digit_steps"]:
            links.append(
                link(
                    (
                        "../motion" + r["study"] + "/"
                        if k in review.STUDY
                        else "../motion641/"
                        if k in climb.NAMES
                        else "../motion638/"
                        if k == cast.KEY
                        else "../motion569/"
                        if k == reject.KEY
                        else "../motion502/pairs/"
                    )
                    + k
                    + ".json",
                    "指根摺疊" if r["digit_fold_steps"] else "指間檢查",
                )
            )
        if r["supplement"]:
            links.extend(
                [
                    link(r["supplement"], "關節補查"),
                    link(
                        r["supplement"].replace("observations.csv", "README.md"),
                        "補查限制",
                    ),
                ]
            )
        if r["secondary"]:
            links.extend(
                [
                    link(r["secondary"], "432 舊版對照"),
                    link("../motion432/skin/views/" + k + ".jpg", "432 手部對照"),
                ]
            )
        if k in (
            "chr_farm_plant",
            "chr_pickup_kneeling",
            "chr_interact_pickup",
            "chr_pickup_table",
        ):
            links.append(
                link(
                    sleeve_room.URL
                    + sleeve_room.ENTRY
                    + "&"
                    + urlencode(dict(gait=k[4:])),
                    "488 袖擺試驗",
                )
            )
            links.append(link("../motion488/motion488/" + k + ".jpg", "488 圖"))
        if k == "chr_ledge_climb_up":
            links.append(
                link(
                    ledge_room.URL + ledge_room.ENTRY + "&gait=ledge_climb_up&bare=1",
                    "492 攀爬複查",
                )
            )
            links.append(link("../motion492/views/chr_ledge_climb_up.jpg", "492 圖"))
            links.append(link("../motion569/chr_ledge_climb_up.json", "492 十指"))
            links.append(link("../motion485/README.md", "平台位移"))
        if r["study"] in ("501", "496", "487") or k in (
            "chr_cook_camp",
            "chr_gather_forage",
        ):
            links.append(link("../motion487/points.csv", "487 骨架點"))
        if r["study"] == "529":
            links.append(link("../motion529/travel.json", "槍尖與位移"))
        if r["study"] in ("530", "532"):
            links.append(link("../motion536/views/" + k + ".jpg", "補拍近景"))
        if r["study"] == "530":
            links.append(link("../motion530/shield.json", "左盾驗證"))
        if r["study"] == "532":
            links.append(link("../motion532/drink.json", "瓶口位置"))
        if r["study"] == "541":
            links.extend(
                [
                    link("../motion541/feed.json", "交付位置"),
                    link("../motion544/views/" + k + ".jpg", "鬆手近景"),
                ]
            )
        if k in dagger.LABELS:
            links.extend(
                [
                    link("../motion590/README.md", "影片與設計"),
                    link("../motion590/landmarks.json", "投影"),
                    link("../motion605/aim.json", "刀尖與杖尖"),
                ]
            )
        if k in vessels.LABELS:
            links.extend(
                [
                    link("../motion596/README.md", "影片與設計"),
                    link("../motion606/release.json", "離手與飛行"),
                    link("../motion596/validation.json", "手指與接觸"),
                ]
            )
        if k in launcher.LABELS:
            links.extend(
                [
                    link("../motion603/README.md", "影片與設計"),
                    link("../motion603/landmarks.json", "投影"),
                    link("../motion609/aim.json", "砲口與方向"),
                    link("../motion603/body/events.json", "彈道與目標"),
                ]
            )
        if k in twincast.LABELS:
            links.extend(
                [
                    link("../motion608/README.md", "影片與設計"),
                    link("../motion608/validation.json", "手指與接觸"),
                    link("../motion612/aim.json", "出手與落點"),
                ]
            )
        if k in twincut.LABELS:
            links.extend(
                [
                    link("../motion607/README.md", "來源與驗證"),
                    link("../motion607/landmarks.json", "影片與關節"),
                    link("../motion613/aim.json", "刀尖與位移"),
                ]
            )
        if k in glider.LABELS:
            links.extend(
                [
                    link("../motion611/views.jpg", "雙手和側面"),
                    link("../motion611/checks.json", "握桿間距與旋向"),
                ]
            )
        if k in maul.LABELS:
            links.extend(
                [
                    link("../motion610/README.md", "影片與設計"),
                    link("../motion610/body/events.json", "命中與位移"),
                    link("../motion618/impact.json", "刃面與錘頭"),
                ]
            )
        if k in focus619.LABELS:
            links.extend(
                [
                    link("../motion614/README.md", "影片與設計"),
                    link("../motion619/aim.json", "焦點與落點"),
                    link("../motion614/validation.json", "動作驗證"),
                ]
            )
        if k in riders.LABELS:
            links.extend(
                [
                    link("../motion622/travel.json", "髖與鞍架"),
                    link("../motion617/chr_mount_idle.json", "待機驗證"),
                    link("../motion617/chr_mount_run.json", "奔跑驗證"),
                ]
            )
        if k in beltknife.LABELS:
            links.extend(
                [
                    link("../motion616/README.md", "影片與設計"),
                    link("../motion616/audit.json", "鞘口與手指"),
                    link("../motion623/seat.json", "刀鞘進出"),
                ]
            )
        if k == sickles.CHAIN:
            links.extend(
                [
                    link("../motion620/README.md", "影片與限制"),
                    link("../motion620/landmarks.json", "影片投影"),
                    link("../motion627/impact.json", "鏈尾與鐮刃"),
                ]
            )
        if k in tube628.LABELS:
            links.extend(
                [
                    link("../motion531/landmarks.json", "吹筒與飛箭投影"),
                    link("../motion621/validation.json", "接觸驗證"),
                    link("../motion628/release.json", "管口與出射"),
                ]
            )
        if k in reap632.LABELS:
            links.extend(
                [
                    link("../motion631/README.md", "回程調整"),
                    link("../motion631/body/events.json", "內刃事件"),
                    link("../motion632/impact.json", "內刃與掛點"),
                ]
            )
        if k == lines633.SLING:
            links.extend(
                [
                    link("../motion624/landmarks.json", "投影與放手"),
                    link("../motion624/audit.json", "手指與繩索"),
                ]
            )
        if k == review.BLOCK:
            links.extend(
                [
                    link("../motion653/grips.jpg", "雙手握柄"),
                    link("../motion653/sight.jpg", "盾面視線"),
                ]
            )
        if k in review.STUDY and review.STUDY[k] in review.REF:
            links.append(link("../" + review.REF[review.STUDY[k]], "支撐驗證"))
        if k == lines633.REEL:
            links.extend(
                [
                    link("../motion625/README.md", "影片與限制"),
                    link("../motion625/body/events.json", "控繩事件"),
                    link("../motion625/validation.json", "接觸與握距"),
                ]
            )
        if k in lines633.LABELS:
            links.extend([link("../motion633/flight.json", "633 舊版放石與收繩")])
        if k in bigblade.LABELS:
            links.extend(
                [
                    link("../motion601/edge.json", "劍刃與位移"),
                    link("../motion588/README.md", "影片與設計"),
                    link("../motion602/" + k + "/summary.json", "動態髮飾"),
                ]
            )
        if k == bigblade.DASH:
            links.append(link("../motion588/sweep.json", "收刀與護手"))
        if k == flag.KEY:
            links.extend(
                [
                    link("../motion594/plant.json", "展開與落點"),
                    link("../motion591/594/summary.json", "動態髮飾檢查"),
                    link("../motion595/views/" + k + ".jpg", "四向遮擋"),
                    link("../motion589/README.md", "側移檢查"),
                    link("../motion586/views/" + k + ".jpg", "遮臉舊版"),
                ]
            )
        if k == swing.KEY:
            links.extend(
                [
                    link("../motion587/shield.json", "劍尖與盾面"),
                    link("../motion592/views/" + k + ".jpg", "內側握劍"),
                ]
            )
        if k in raised.LABELS:
            links.append(link("../motion585/stance.json", "姿勢與軸向"))
        if k in solo.LABELS:
            links.extend(
                [
                    link(
                        solo.URL + solo.ENTRY + "&" + urlencode(dict(gait=k[4:])),
                        "只持盾試播",
                    ),
                    link("../motion584/views/" + k + ".jpg", "只持盾近照"),
                ]
            )
        if k == ground.TRAP:
            links.append(link("../motion582/floor.json", "落地與釋放"))
        if k == ground.IDLE:
            links.append(link("../motion576/audit.json", "雙手握錘"))
        if r["study"] == "579":
            links.extend(
                [
                    link("../motion579/shield.json", "盾面驗證"),
                    link("../motion570/README.md", "雙手持握與退步"),
                    link("../motion570/free_hand.jpg", "右空手研究"),
                ]
            )
        if r["study"] == "572":
            links.extend(
                [
                    link("../motion572/aim.json", "杖頭與目標"),
                    link("../motion562/README.md", "120 Hz 手掌檢查"),
                    link("../motion550/projection.png", "動作觀測"),
                ]
            )
        if r["study"] == "580":
            links.extend(
                [
                    link("../motion580/alternate/views/" + k + ".jpg", "另一配色"),
                    link("../motion580/swaps.json", "裝卸切換"),
                ]
            )
        if r["study"] == "560":
            links.append(link("../motion560/shield.json", "前刺與護胸"))
        if r["study"] == "638":
            links.extend(
                [
                    link("../motion556/sole/views/" + k + ".jpg", "原始播放"),
                    link("../motion638/sole.json", "鞋底高度"),
                    link("../motion551/contact.jpg", "左手避膝"),
                ]
            )
        if r["study"] == "550":
            links.append(link("../motion550/projection.png", "法杖投影"))
        if r["study"] == "548":
            links.extend(
                [
                    link("../motion548/shield.json", "劍尖與盾"),
                    link("../motion555/views/" + k + ".jpg", "雙手握把"),
                ]
            )
        if r["study"] == "547":
            links.extend(
                [
                    link("../motion547/paper.json", "紙頁驗證"),
                    link("../motion552/views/" + k + ".jpg", "翻頁近景"),
                ]
            )
        if r["study"] == "546":
            links.extend(
                [
                    link("../motion546/flight.json", "飛行軌跡"),
                    link("../motion540/README.md", "接掌驗證"),
                ]
            )
        if r["study"] == "542":
            links.append(link("../motion549/" + k + "/bounds.json", "頭髮與頭飾"))
        if r["study"] == "542":
            links.extend(
                [
                    link("../motion542/shield.json", "斧盾軌跡"),
                    link("../motion545/views/" + k + ".jpg", "頭頂與左手"),
                ]
            )
        if r["study"] == "531":
            links.append(link("../motion531/projection.png", "531 影片投影"))
        if r["study"] in ("519", "532", "541"):
            links.append(link("../motion519/points.csv", "519 關節標記"))
        if r["study"] in ("514", "530"):
            links.append(link("../motion514/landmarks.json", "514 關節標記"))
        if r["study"] == "516":
            links.append(link("../motion521/summary.json", "袖擺交叉"))
        if r["study"] == "516":
            links.append(link("../motion516/direction.json", "槍尖與目標"))
        if r["study"] == "510":
            links.append(link("../motion506/README.md", "穿髮複核"))
        if r["study"] in ("516", "503", "529"):
            links.append(link("../motion503/landmarks.json", "503 關節標記"))
        if r["study"] in ("486", "499", "510"):
            links.append(link("../motion486/landmarks.json", "486 關節標記"))
        if k == weapons.HAMMER:
            links.append(link("../motion506/bounds.json", "499 錘柄穿髮"))
        if r["study"] == "499":
            links.append(
                link(
                    "../motion499/direction.json"
                    if not k.endswith("block")
                    else "../motion495/targets.json",
                    "方向與目標",
                )
            )
        if r["study"] == "484":
            links.append(
                link(
                    "../motion473/landmarks.json"
                    if k == "chr_reload_2h"
                    else "../motion459/points.csv",
                    "關節標記",
                )
            )
            if k == last_room.CUT:
                links.append(link(r["extras"], "俯視左手"))
        if k in ("chr_farm_plant", "chr_pickup_kneeling", "chr_interact_pickup"):
            links.append(link("../motion481/" + k + ".jpg", "袖擺"))
        if r["study"] == "475":
            links.append(link("../motion475/views/" + k + ".jpg", "475 掌向"))
        if r["study"] in ("466", "469", "470"):
            links.append(link("../motion456/landmarks.json", "關節標記"))
        if r["study"] in ("468", "476"):
            links.append(link("../motion459/points.csv", "關節標記"))
        if r["study"] == "458":
            links.append(link("../motion451/landmarks.json", "關節標記"))
        if r["study"] in ("446", "450"):
            links.append(
                link(
                    "../motion"
                    + ("439" if r["study"] == "446" else "447")
                    + "/landmarks.json",
                    "關節標記",
                )
            )
        if r["observed"].startswith("partial") and r["reference"].startswith(".."):
            links.append(link(r["reference"], "觀測"))
        category = "既有" if r["batch"] == "428" else "擴充"
        route = {
            "free": "空手",
            "conditional": "情境",
            "shared fist / katar": "拳法共用",
            "held": "持具",
        }[r["route"]]
        desc = r["applied_source"]
        label = (
            "來源待追溯"
            if category == "既有"
            else "別名待查"
            if r["trace"] == "alias_unresolved"
            else "有同名紀錄"
        )
        if r["body_trace"]:
            label = {
                "library_transfer_supported": "共用庫來源與動態轉移有證據",
                "library_retarget_declared": "來源重建到共用庫，轉移待追",
                "authored_library": "共用庫自製",
                "cmu_referenced_archive": "CMU 封存參考",
                "cmu_referenced_local": "CMU 本機參考",
            }.get(r["body_trace"], "未找到原始錄製")
        if r["design"] not in ("bare only", "bare field cast", "none"):
            label = "原動作或候選紀錄另列於 CSV"
        rows.append(
            f"""<tr data-group="{category} {route} {r["study"]} {"unmounted" if not r["preview"] else "mounted"}"><td><b>{escape(r["task"])}</b><small>{k}</small><td>{r["batch"]} · {route}<td>{escape(desc)}<small>{label}</small><td>{escape(r["notes"])}<small>{escape(r["mode"])}</small><td>{"　".join(links)}</tr>"""
        )
    page = (
        """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 428 · 動作擴充紀錄</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:3vw auto;width:min(1320px,94vw);font:16px/1.6 system-ui;background:#f5f7fa;color:#1a2c40}a{color:#07625f;text-underline-offset:3px}header,small{display:block;color:#51677c}h1{margin:.2em 0}nav{display:flex;flex-wrap:wrap;gap:20px;padding:1em 0}input,select{padding:9px;background:white;border:1px solid #b4c2cc;border-radius:5px;color:inherit;font:inherit}section{background:#152f43;color:white;padding:1em 1.3em;border-radius:9px}table{border-collapse:collapse;width:100%;font-size:14px;background:white}td,th{padding:.9em;vertical-align:top;border-bottom:1px solid #dde5ee;text-align:left}th{background:#dae5ef}td:nth-child(3){max-width:26em}td:nth-child(4){max-width:24em}td:last-child{min-width:110px}div{overflow:auto}b{font-weight:650}output{margin:auto 0}</style>
<header>AGC　／　雨森 428　／　動作來源與試播</header><h1>213 筆動作紀錄</h1>
<section>@current 本機試播　·　既有 @prior / 158　·　擴充 55 / 55（含 4 段替代轉向）<br>空手 94 段　·　持具 @held 段　·　影片投影與原創補足範圍請見各段觀測<br>每筆只計一次。已試播代表至少一種配置有抽樣畫面，其他握法、動作銜接、遊戲實測和授權仍待逐項確認。</section>
<details><summary>骨架來源與檢查範圍</summary>既有 158 段已追到匯出版本。原始錄製與使用條件依個別證據判定。空手 445 與 475 版共 93 段、4,149 步未檢出異指相穿，5 段握拳有局部指根摺疊。蹲姿、轉向、落地與翻越已比對支撐。攀上平台仍待核對支撐。持具影片提供可見關節投影與事件時序，遮蔽區、深度和五指由雨森骨架重新設計。</details>
<nav>@primary@newest</nav><details><summary>既有檢查與對照短片</summary><nav><a href="../motion523/amemori-522-heavy.mp4">522 重錘與大劍</a><a href="../motion523/amemori-522-field.mp4">522 長槍、營火與採果</a><a href="../motion526/views/chr_atk_axe_hammer_2h_front.jpg">手套換裝</a>@film<a href="http://127.0.0.1:19330/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=gather_forage">518 動作對照</a><a href="../motion520/wide/amemori-spear-camp.mp4">長槍與野外活動短片</a><a href="../motion515/amemori-heavy-510.mp4">重錘與大劍修正版</a><a href="../motion507/amemori-workshop.mp4">採礦與鍛造短片</a><a href="../motion509/518/branches.csv">518 握持與事件</a><a href="../motion504/amemori-heavy.mp4">499 重錘舊版與大劍</a><a href="../motion502/capture/status.html">空手指間檢查</a><a href="../motion498/switches.json">496 切換檢查</a><a href="../motion518/agreement.csv">518 曲線核對</a><a href="../motion488/summary.json">袖擺接觸</a><a href="../motion474/amemori-daily.mp4">生活互動短片</a><a href="../motion475/facing.csv">475 掌向</a><a href="../motion464/amemori-fishing.mp4">釣魚四段短片</a><a href="../motion461/amemori-combat.mp4">劍盾與持弓短片</a><a href="../motion445/README.md">445 複核</a><a href="../motion442/wrist445.csv">445 逐腕檢查</a><a href="../motion463/facing.csv">掌向抽查</a><a href="../motion453/resume1798270592453370100/status.html">453 接觸比對</a><a href="../motion446/film/amemori-bow.mp4">弓箭四視圖短片</a><a href="../motion445/capture/status.html">445 空手進度</a><a href="../motion440/README.md">46 段來源證據</a><a href="../motion442/wrist432.csv">432 逐腕檢查</a><a href="../motion432/capture/status.html">432 穿衣擷取進度</a><a href="../motion430/capture/status.html">430 對照進度</a><a href="../motion429/index.html">來源總表</a><a href="../motion437/contact/reverse.jpg">伐木背側檢查</a><a href="hair/distances.csv">髮飾逐幀</a></nav>
</details><nav><input id="q" placeholder="查動作、來源或武器" aria-label="篩選"><select id="scope" aria-label="類別"><option value="">全部</option><option>既有</option><option>擴充</option><option>空手</option><option>持具</option><option>情境</option><option>拳法共用</option><option value="unmounted">未試作</option></select><output id="count"></output></nav>
<div><table><thead><tr><th>名稱與識別碼<th>批次<th>骨架來源紀錄<th>審查與待辦<th>本機證據</thead><tbody>"""
        + "".join(rows)
        + """</tbody></table></div>
<script>const field=document.querySelector('#q'),scope=document.querySelector('#scope');function apply(){let n=0;for(const r of document.querySelectorAll('tbody tr')){r.hidden=!r.dataset.group.includes(scope.value)||!r.textContent.toLowerCase().includes(field.value.trim().toLowerCase());if(!r.hidden)n++}document.querySelector('#count').textContent=n+' / 213'}scope.onchange=field.oninput=apply;apply()</script></html>"""
    )
    held = sum(
        r["design"] not in ("bare only", "bare field cast", "none") for r in items
    )
    observed = sum(
        r["observed"] not in ("none", "orientation only") and r["design"] == "none"
        for r in items
    )
    page = (
        page.replace("@held", str(held))
        .replace("@partial", str(observed))
        .replace("@open", str(sum(r["design"] == "none" for r in items) - observed))
    )
    page = page.replace(
        "@prior", str(sum(r["batch"] == "428" and bool(r["preview"]) for r in items))
    )
    page = page.replace(
        "@primary",
        link(review.URL + "&gait=land_heavy", f"{review.CURRENT} 合併試播室"),
    )
    from motion651_dashboard import build as dashboard

    dashboard()
    page = page.replace("@current", str(review.CURRENT))
    latest = [
        ("motion438/progress.html", "骨架進度看板"),
        (f"motion630/{review.CURRENT}/Amemori-428-motions.glb", "53 骨骼 GLB"),
        (f"motion630/{review.CURRENT}/README.md", "骨架使用說明"),
        (f"motion630/{review.CURRENT}/adapter.json", "遊戲分支索引"),
        (f"motion509/{review.CURRENT}/outside.csv", "62 段未接入"),
        (f"motion630/{review.CURRENT}/clips.csv", "骨架時長與取樣"),
        (f"motion630/{review.CURRENT}/hands.csv", "逐鍵骨架檢查"),
        ("motion645/evidence.csv", "119 段原始觀測分級"),
        ("motion635/LEDGE.md", "支撐限制"),
        (f"motion{review.SWITCH}/switches.json", f"{review.CURRENT} 物件切換"),
        ("motion662/subframes.csv", "蹲姿與轉向支撐"),
        ("motion663/audit.json", "盾反與魚叉回拉"),
        ("motion639/visual.csv", "空手逐段目視複核"),
        ("motion635/wrists.csv", "修正前腕部量測"),
        ("motion635/hand_views.csv", "手部峰值近景"),
        ("motion635/field_compare.csv", "施放掌向比對"),
        ("motion641/skin.json", "攀台九組接觸"),
        ("motion642/README.md", "翻滾與閃避"),
        ("motion638/twist.json", "場域施放旋轉修正"),
        ("motion599/amemori-594-guard.mp4", "劍盾與破防短片"),
        ("motion599/amemori-594-field.mp4", "架防、施放與放置短片"),
        (f"motion{review.CURRENT}/agreement.csv", "試播骨架比對"),
        (f"motion509/{review.CURRENT}/branches.csv", "遊戲分支與事件"),
        ("motion604/switches.json", "601 舊物件釋放"),
        ("motion569/paired.json", "空手交叉檢查"),
        ("motion429/sources/actions.csv", "158 段來源"),
        ("motion438/register.csv", "下載逐段明細"),
    ]
    page = page.replace(
        "@newest",
        "".join(
            link("../" + src, title) for src, title in latest if (ART / src).is_file()
        ),
    )
    page = page.replace(
        "@film",
        link("../motion490/amemori-expansion.mp4", "四項擴充短片")
        if (ART / "motion490/amemori-expansion.mp4").exists()
        else "",
    )
    (ROOT / "index.html").write_text(page, encoding="utf8")
    print(Counter(r["study"] for r in items))


if __name__ == "__main__":
    write()
