"""Build a local, offline motion review dashboard alongside the authoritative register."""

import csv
import os
import motion668_review as review
from motion687_overlay import overlay
from motion700_contract import sync
from hashlib import sha256
from datetime import datetime
import json
from pathlib import Path
from collections import Counter
from urllib.parse import urlencode
from PIL import Image

ROOT = Path(__file__).resolve().parents[2] / "Art/_incoming/motion438"
ART = ROOT.parent


def table(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def read(path):
    return json.loads(path.read_bytes())


def check(test, msg):
    if not test:
        raise ValueError(msg)


def current_library(view):
    folder = ART / "motion786"
    manifest = read(folder / "manifest.json")
    index = {r["id"]: r for r in view}
    coverage = {r["clip"]: r for r in table(ART / "motion786/coverage.csv")}
    parity = {r["clip"]: r for r in table(folder / "review.csv")}
    adapter = {r["clip"]: r for r in read(folder / "game-adapter.json")["clips"]}
    check(
        len(coverage) == 124 and len(parity) == 218 and set(adapter) == set(parity),
        "786 inventory",
    )
    for action in table(folder / "actions.csv"):
        k = action["clip"]
        entry = adapter[k]
        image = ROOT / action["capture"]
        with Image.open(image) as im:
            n = im.height // 328
        source = image.with_suffix(".json")
        check(sha256(source.read_bytes()).hexdigest() == parity[k]["receipt"], k)
        data = read(source)
        if k not in index:
            check(k in manifest["extra"] and not entry["bound"], k)
            hand = "單手" if entry["hand"] == "right" else "雙手"
            index[k] = dict(
                id=k,
                batch="槍械擴充",
                bare=False,
                adapterModes=0,
                priority="",
                candidate=None,
                fold=0,
                armDiff=None,
                kind="analog",
                extra="",
                tier="",
                modes=0,
                gate="equipment",
                events=[],
                contact=None,
                sourceSamples=0,
                axisReview=False,
                proposal=dict(
                    kind="candidate",
                    modes=[entry["hand"]],
                    direction=hand + "朝角色前方",
                    condition="裝備對應槍種",
                    limitations="出膛與特效時刻待遊戲接入。",
                    cues=entry["proposed_events"],
                ),
                license="unresolved",
            )
        row = index[k]
        row.update(
            name=action["family"],
            study=action["view"],
            live=action["player"],
            pic=action["capture"],
            cols=data["cols"],
            views=n,
            steps=len(data["frames"]),
            duration=float(entry["seconds"]),
            design=action["design"],
            checked=action["view"] != "785",
            ref="../motion786/coverage.csv",
            source="428 · " + action["design"] + " 全身設計",
            note="以角色比例設計並核對武器掛點。"
            + (
                "第 "
                + action["event_frame"]
                + " 幀為"
                + ("提案事件。" if not row["modes"] else "動作事件。")
                if action["event_frame"]
                else "未另設遊戲事件。"
            ),
            insight=coverage[k]["limitations"],
            armEvidence=None,
            twists=[],
            axisReview=False,
            revision=True,
        )
    for k, row in index.items():
        row["err"] = float(parity[k]["peak_deg"])
        row["live"] = row["live"].replace(":19542/", ":19597/")
        if k == "chr_dodge_miss":
            row.update(
                supplement="../motion777/README.md",
                supplementText="第 7 到 8 幀為快速收臂。右上臂擺動 62.69°，手腕未翻面。",
            )
        if k in coverage:
            row["report"] = ""
            c = coverage[k]
            supplements = {
                "chr_atk_spear_2h_front": (
                    "778/comparison.json",
                    "後肘低於肩 57.49 mm，影片接觸時被遮住。",
                ),
                "chr_atk_spear_2h_ranged": (
                    "778/comparison.json",
                    "後肘低於肩 54.46 mm，影片握點不完全可見。",
                ),
                "chr_atk_scythe_reap": (
                    "779/README.md",
                    "雨森兩掌相距 420 mm，影片能分辨握點，無法量出實際距離。",
                ),
                "chr_atk_rocket_launcher_2h_line": (
                    "780/observations.csv",
                    "新影片可辨肩扛發射和目標方向，手腕受遮擋。手臂另用同類射擊影片補足。",
                ),
                "chr_weapon_draw": (
                    "769/README.md",
                    "第 6 幀拔刀特效，僅驗腰刀與刀鞘。",
                ),
                "chr_weapon_sheathe": ("772/seat.json", "第 11 幀入鞘，沒有遊戲事件。"),
                "chr_crouch_block": (
                    "770/README.md",
                    "已檢查盾面覆蓋與視線，僅驗右劍左盾。",
                ),
                "chr_atk_sword_1h_front": (
                    "771/README.md",
                    "下斬第 10 幀，影片接觸時手腕受遮擋。僅驗右劍左盾。",
                ),
            }
            if k in supplements:
                path, text = supplements[k]
                check((ART / ("motion" + path)).is_file(), k + " supplement")
                row.update(supplement="../motion" + path, supplementText=text)
            row.update(
                evidence=c["tier"],
                needsArm=c["priority"] == "P0",
                noChain=c["tier"] == "partial",
                needsSolve=c["tier"] == "proxy",
                sourceSamples=c["same_side_samples"],
                currentSource=c["source"],
            )
    check(len(index) == 218 and set(index) == set(parity), "integrated view")
    from human_deformation import read as read_glb

    _, doc, get = read_glb(folder / "Amemori-428-motions.glb")
    for clip in doc["animations"]:
        row = index[clip["name"]]
        row["keys"] = max(len(get(s["input"])) for s in clip["samplers"])
    return sorted(index.values(), key=lambda r: (-int(r["study"]), r["id"])), manifest


def build():
    pack = review.PACK
    register = table(ROOT / "register.csv")
    manifest = read(pack / "manifest.json")
    clips = {r["clip"]: r for r in table(pack / "clips.csv")}
    reviews = {r["clip"]: r for r in table(ART / "motion639/visual.csv")}
    game = {r["clip"]: r for r in read(pack / "adapter.json")["clips"]}
    fk = {r["clip"]: r for r in table(pack / "hands.csv")}
    parity = {r["clip"]: r for r in table(pack / "room-deltas.csv")}
    check(set(parity) == set(clips), "export coverage")
    switches = read(ART / f"motion{review.SWITCH}/switches.json")
    check(not switches["problems"], "switch regression")
    check(
        len(register) == len(clips) == len(game) == len(fk) == 213
        and len(reviews) == 94,
        "catalog",
    )
    rapid = {r["clip"] for r in table(ART / "motion642/rapid.csv")}
    special = {
        "chr_ledge_climb_up": "手臂交穿已排除。須依實際平台高度確認抬升、鎖掌與放手時機。",
        "chr_field_deploy": "腕部軸轉已移到前臂。鞋底接地穩定，場景中的放置位置仍待驗證。",
        "chr_vault_obstacle": "第 6–11 幀右指朝下。確認跨越是否需要手掌支撐。",
        "chr_land_heavy": "重落地右掌偏高，確認支撐接觸。",
        "chr_command_recall": "第 11–14 幀手指與臉僅在投影重合。三維檢查未接觸，保留原動作。",
        "chr_atk_harpoon_reel": "回拉依分段影片設計，仍缺雙手連續回拉的完整觀測。",
        "chr_perfect_block": "盾面遮眼和手套拇指突出，待確認視線與握持。",
        "chr_atk_ranged_arc": "補查發現畫面介面遮住握持區，請核對出手高度與角度。",
    }
    view = []
    for r in register:
        k = r["clip"]
        c = clips[k]
        g = game[k]
        bare = k in reviews
        check(
            c["study"] == r["study"]
            and r["local_visual"] == "sampled"
            and bare == r["design"].startswith("bare"),
            k,
        )
        path = ROOT / r["image"]
        check(path.resolve().is_relative_to(ART.resolve()), "image")
        receipt = read(path.with_suffix(".json"))
        cols = receipt["cols"]
        with Image.open(path) as im:
            check(
                im.width == 318 * len(cols)
                and im.height in (1312, 1968)
                and len(cols) == int(c["sampled_views"])
                and receipt["clip"] == k,
                k + " sheet",
            )
            count = im.height // 328
        priority = special.get(k, "")
        if k in rapid:
            priority = (
                "右手中指在匯出檔第 4 幀穿過下巴。673 版已複核前臂修正，尚待合併。"
                if k == "chr_dodge_miss"
                else "翻滾恢復快速，需檢查足趾與地面接觸。"
            )
        if k == "chr_command_recall":
            r["notes"] = priority
            priority = ""
        if k in review.STUDY:
            priority = ""
        args = dict(
            character="chr_protagonist_amemori_sumiha",
            version="local:chr_protagonist_amemori_sumiha:astra_fit",
            gait=k[4:],
        )
        if r["design"] == "bare only":
            args["bare"] = "1"
        url = review.URL.split("?")[0] + "?" + urlencode(args, safe=":")
        ref = r["reference"]
        ref = (
            ref
            if ref.startswith("../") and (ROOT / ref).is_file()
            else (
                "../motion429/sources/actions.csv"
                if r["batch"] == "428"
                else "../motion429/all-actions.csv"
            )
        )
        mark = r["primary_evidence"]
        extra = r["supplement"]
        issue = reviews.get(k, {}).get("issue", "") or r["primary_limit"]
        arm = r["wrist_bend"]
        if r["study"] == "475":
            arm = r["bend475"]
        delta = parity[k]
        check(
            int(delta["bones"]) == 53
            and float(delta["wrist"]) < 0.01
            and float(delta["digit"]) < 0.01,
            k + " joint deltas",
        )
        cross = read(pack / "crossings" / (k + ".json")) if bare else None
        if cross:
            check(cross["rate"] == 30 and k == cross["clip"], k + " skin")
        candidate = None
        if bare and review.CURRENT == 667:
            trial = ART / "motion676" / (k + ".json")
            if trial.exists() and trial.stat().st_size:
                result = read(trial)
                check(result["clip"] == k and result["rate"] == 120, k + " candidate")
                candidate = len(result["hits"])
        view.append(
            dict(
                id=k,
                checked=k in review.STUDY,
                armDiff=round(float(delta["arm"]), 3),
                contact=len(cross["hits"]) if cross else None,
                skinSteps=cross["keys"] if cross else None,
                candidate=candidate,
                independent="../motion665/README.md"
                if k in ("chr_command_recall", "chr_dodge_miss")
                else "",
                test=(
                    "../" + review.REF[int(r["study"])]
                    if k in review.STUDY and int(r["study"]) in review.REF
                    else "../motion653/grips.jpg"
                    if k == review.BLOCK
                    else "../motion654/observations.csv"
                    if k == review.REEL
                    else ""
                ),
                name=r["task"],
                batch=r["batch"],
                study=r["study"],
                bare=bare,
                priority=priority,
                fold=int(r["digit_fold_steps"] or 0),
                bend=round(float(arm), 1) if arm else None,
                design=r["design"],
                insight=issue,
                note=r["notes"],
                source=r["applied_source"],
                license=r["applied_license"],
                ref=ref,
                kind=mark,
                extra=extra,
                live=url,
                pic=r["image"],
                cols=cols,
                views=count,
                steps=int(c["checked_steps"]),
                duration=round(float(c["duration_s"]), 3),
                keys=int(fk[k]["keys"]),
                adapterModes=len(g["branches"]),
            )
        )
    view.sort(key=lambda r: (-int(r["study"]), r["id"]))
    check(
        Counter(r["kind"] for r in view)
        == {"arm_xy": 92, "proxy_xy": 24, "aggregate_only": 3, "": 94},
        "primary evidence",
    )
    check(
        len({r["id"] for r in view}) == 213
        and sum(len(r["cols"]) for r in view)
        == sum(int(c["sampled_views"]) for c in clips.values()),
        "sampling",
    )
    release = overlay(view)
    audit = read(ART / "motion727/coverage.json")
    chain = {v["clip"]: v for v in audit["clips"]}
    check(
        audit["stage"] == 723
        and len(chain) == 119
        and set(chain) == {r["id"] for r in view if not r["bare"]},
        "arm studies",
    )
    for r in view:
        if r["bare"]:
            continue
        v = chain[r["id"]]
        r["armEvidence"] = {
            key: v[key]
            for key in (
                "frames",
                "chain",
                "applied_chain",
                "longest",
                "applied_longest",
                "applied_consecutive",
                "usage",
                "priority",
                "measured",
                "applied",
            )
        }
        for field in ("applied", "measured"):
            for part in v[field].split(" | "):
                check((ART / part).is_file(), part)
        r["needsArm"] = v["priority"] == "P0"
        r["needsSolve"] = v["usage"] == "supplement_unlinked"
        r["noChain"] = not v["applied_chain"]
        r["sourceSamples"] = v["applied_chain"]

    index, branches = sync(pack / release["folder"])
    proposal = read(ART / "motion703/proposal.json")
    extensions = {x["clip"]: x for x in proposal["clips"]}
    check(
        len(extensions) == len(proposal["clips"])
        and set(extensions) == {k for k, v in branches.items() if not v}
        and proposal["source"]["game_blob"] == index["blob"],
        "proposal coverage",
    )
    axes = table(pack / release["folder"] / "axes.csv")
    angles = {(row["clip"], row["side"]): row for row in axes}
    check(len(angles) == len(axes) == 2 * len(view), "signed hands")
    for r in view:
        r["twists"] = []
        for side in ["Left", "Right"]:
            reading = angles[r["id"], side]
            r["twists"].append(
                [
                    float(reading[f"{q}_{end}"])
                    for q in ["wrist_twist", "plane"]
                    for end in ["min", "max"]
                ]
            )
        r["axisReview"] = any(max(abs(x) for x in v[2:]) > 125 for v in r["twists"])
        ext = extensions.get(r["id"])
        if ext:
            check(
                not ext["adopted"]
                and not ext["scene_tested_in_unity"]
                and abs(ext["seconds"] - r["duration"]) < 0.001,
                "proposal timing",
            )
            r["proposal"] = {
                k: ext[k]
                for k in (
                    "condition",
                    "limitations",
                    "kind",
                    "gate",
                    "variant_of",
                    "modes",
                    "cues",
                    "events",
                    "direction",
                )
            }
            r["gate"] = ext["gate"]
        modes = branches[r["id"]]
        r["modes"] = len(modes)
        r["events"] = list(
            dict.fromkeys(b["events"] for b in modes.values() if b["events"])
        )
    view.sort(key=lambda r: (-int(r["study"]), r["id"]))
    switch_id = {730: 734, 723: 724, 716: 719, 715: 718, 707: 708, 705: 706}.get(
        release["version"], 699
    )
    switches = read(ART / f"motion{switch_id}/switches.json")
    check(not switches["problems"], "equipment changes")
    catalog = pack / release["folder"] / "catalog.csv"
    columns = "id name batch study bare source tier note priority insight ref extra live pic keys modes adapterModes steps err checked test independent report gate axisReview needsArm needsSolve noChain sourceSamples".split()
    with catalog.with_suffix(".tmp").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        w.writeheader()
        for r in view:
            row = dict(r)
            if not r["bare"]:
                row["report"] = ""
            for key in ("ref", "extra", "pic", "test", "independent", "report"):
                if row.get(key) and not row[key].startswith("http"):
                    target = (ROOT / row[key]).resolve()
                    check(target.is_file(), str(target))
                    row[key] = Path(os.path.relpath(target, catalog.parent)).as_posix()
            w.writerow(row)
    catalog.with_suffix(".tmp").replace(catalog)
    view, manifest = current_library(view)
    switch_id = 774
    switches = read(ART / "motion774/switches.json")
    check(not switches["problems"], "772 switches")
    result = dict(
        **release,
        rows=view,
        gameSource=index["source"],
        gameBlob=index["blob"],
        tracks=manifest["tracks"],
        stamp=datetime.now().astimezone().strftime("%Y/%m/%d %H:%M"),
        switches=len(switches["records"]),
        removed=sum(len(x["removed"]) for x in switches["records"]),
    )
    result["version"] = 785
    template = (
        Path(__file__).with_name("motion651_dashboard.html").read_text(encoding="utf-8")
    )
    template = (
        template.replace("@PLAY@", str(result["version"]))
        .replace("@CURRENT@", str(review.CURRENT))
        .replace("@SWITCH@", str(switch_id))
    )
    for tier in ("partial", "one_chain", "two_chains"):
        template = template.replace(
            f"@{tier}@", str(sum(r["tier"] == tier for r in view))
        )
    result["revision"] = sha256(
        (template + json.dumps(result, sort_keys=True)).encode()
    ).hexdigest()
    page = template.replace(
        "__PROGRESS_DATA__",
        json.dumps(result, ensure_ascii=False, separators=(",", ":")).replace(
            "<", r"\u003c"
        ),
    )
    temp = ROOT / "progress.html.part"
    temp.write_text(page, encoding="utf-8")
    temp.replace(ROOT / "progress.html")
    marker = ROOT / "progress-version.js.part"
    marker.write_text(
        "window.AGCrevision=" + json.dumps(result["revision"]) + ";", encoding="utf-8"
    )
    marker.replace(ROOT / "progress-version.js")
    print(
        len(view),
        sum(bool(r["extra"]) for r in view),
        sum(bool(r["priority"]) for r in view),
        len(page),
    )


if __name__ == "__main__":
    build()
