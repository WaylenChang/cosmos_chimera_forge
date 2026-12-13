"""Generate two independent motion worksheets from a version-bound review card."""
import argparse
import hashlib
import json
import os
import struct
from pathlib import Path
from urllib.parse import quote

from quality_gate import RUBRIC, digest

ART_VERSION = "BOTW-1"
ART_CRITERIA = ("意圖輪廓", "承重接觸", "動力傳遞", "節奏餘勢", "銜接控制")
FILES = ("第一梯次_基礎動作驗收.md", "第二梯次_擴充動作驗收.md")
BASIC = {"idle": "chr_idle", "run": "chr_run", "jump": "chr_jump",
         "support": "squat_to_stand", "roll": "chr_roll_dodge"}
TITLES = dict(idle="待機", run="跑步", jump="跳躍", support="蹲起", roll="翻滾")
PAIRS = {"Run to jump": ("run", "jump"), "Run to standing idle": ("run", "idle"),
         "Roll to standing idle": ("roll", "idle")}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def strings(value, field):
    if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value):
        raise ValueError(f"{field} must be a list of nonempty strings")
    return value


def glb_clips(path):
    with path.open("rb") as f:
        head = f.read(20)
        if len(head) != 20:
            raise ValueError(f"Truncated GLB: {path}")
        magic, version, length, size, kind = struct.unpack("<4sIIII", head)
        if (magic, version, kind) != (b"glTF", 2, 0x4E4F534A) or length != path.stat().st_size or size > length - 20:
            raise ValueError(f"Invalid GLB: {path}")
        anim = json.loads(f.read(size)).get("animations", [])
    clips = strings([a.get("name") for a in anim], str(path))
    if len(set(clips)) != len(clips):
        raise ValueError(f"Duplicate animation names: {path}")
    return set(clips)


def linked(path, out, label=None):
    try:
        target = Path(os.path.relpath(path.resolve(), out.resolve())).as_posix()
    except ValueError:
        target = path.resolve().as_posix()
    return f"[{label or path.name}]({quote(target, safe='/:')})"


def bound_formats(card, root, out, native, handroot):
    formats, sources = {}, []
    if native.keys() - card["assets"].keys():
        raise ValueError("Native readback references unbound assets")
    for name, expected in card["assets"].items():
        path = root / name
        if digest(path) != expected:
            raise ValueError(f"Asset SHA-256 mismatch: {path}")
        sources.append(f"- {linked(path, out)} · {expected}")
        if path.suffix.lower() == ".glb":
            formats[name] = glb_clips(path)
        elif path.suffix.lower() == ".blend":
            formats[name] = None
            if name in native:
                r = native[name]
                if r["sha256"] != expected or not r["evidence"]:
                    raise ValueError(f"Unbound native readback: {name}")
                formats[name] = set(strings(r["clips"], name))
                for item in strings(r["evidence"], "native evidence"):
                    if not (handroot / item).is_file():
                        raise ValueError(f"Missing native evidence: {item}")
                    sources.append("  - 原生片段讀回 " + linked(handroot / item, out))
    if not any(v is not None for v in formats.values()):
        raise ValueError("At least one actual clip inventory is required")
    return formats, sources


def review_details(card, rowid, root, out):
    row = card.get("review", {}).get(rowid)
    lines = []
    if row is None:
        lines.append("- 正式卡尚無此片段的獨立評分。")
    else:
        lines.append(f"- 來源列　review/{rowid}")
        for k, sub in row.items():
            if isinstance(sub, dict) and "score" in sub:
                score = sub["score"] if sub["score"] is not None else "待評"
                notes = " ".join(str(sub[x]) for x in ("note", "finding") if sub.get(x))
                lines.append(f"- {k}　{score}／門檻 {sub.get('minimum', '未列')}　{notes}")
                lines.extend("  - " + linked(root / ev, out, ev) for ev in sub.get("evidence", []))
        if row.get("issues"):
            lines.append("- 問題　" + json.dumps(row["issues"], ensure_ascii=False))
    for unit in card.get("work_units", {}).values():
        member = unit.get("members", {}).get(rowid, {})
        for oid in member.get("observation_ids", []):
            ob = card["shared_observations"][oid]
            lines.append(f"- 觀測 {oid}　{ob.get('scope', '')}")
            if ob.get("still_required"):
                lines.append("  - 待補　" + ob["still_required"])
            lines.extend("  - " + linked(root / ev, out, ev) for ev in ob.get("evidence", []))
    for key, title in (("repair_defects", "未決缺陷"), ("blocked_by", "原卡相依"), ("not_applicable", "原卡適用性")):
        if rowid in card.get(key, {}):
            lines.append(f"- {title}　" + json.dumps(card[key][rowid], ensure_ascii=False))
    return lines


def motion_verdict(card, clip):
    key = "motion/" + clip
    states = {u["members"][key]["status"] for u in card.get("work_units", {}).values()
              if key in u.get("members", {}) and u["members"][key].get("status")}
    if len(states) > 1:
        raise ValueError(f"Conflicting work-unit verdicts: {clip}")
    if states:
        return states.pop()
    row = card.get("review", {}).get(key, {})
    if row.get("status"):
        return row["status"]
    return "部分" if any(isinstance(v, dict) and v.get("score") is not None for v in row.values()) else "待驗"


def basic_summary(card, basic, transitions, actual):
    counts = {}
    lines = ["## 基本動作摘要", "", "| 動作 | 片段 | 當版結果 |", "|---|---|---|"]
    for profile, name in basic.items():
        status = motion_verdict(card, name) if name in actual else "待驗（缺片段）"
        counts[status] = counts.get(status, 0) + 1
        lines.append(f"| {TITLES[profile]} | {name} | {status} |")
    lines += ["", "基本五項合計　" + "、".join(f"{v} 項{k}" for k, v in counts.items()), "",
              "### 必要基本轉場", "", "| 轉場 | 當版結果 |", "|---|---|"]
    for name in transitions:
        state = motion_verdict(card, name) if name in actual else "待驗（缺片段）"
        lines.append(f"| {name} | {state} |")
    return lines + [""]


def body_summary(clips, delivered, source, source_dir, out):
    records = source.get("body_review", {})
    if not isinstance(records, dict) or records.keys() - set(clips):
        raise ValueError("Unexpected extended body review IDs")
    lines = ["## 其他動作骨架", "",
             "正常速度看全身。循環動作跨首尾播放；單次動作看起勢、收勢及接回。穿戴、穿模及功能另見第二張。", "",
             "| 片段 ID | 身體自然 | 肢體協調 | 動作連貫 | 結果 | 同版實播證據 | 觀察 |",
             "|---|---|---|---|---|---|---|"]
    passed = 0
    for clip in clips:
        cells = ["待驗"] * 3
        state = "待驗" if clip in delivered else "待交付"
        links = []
        if clip in records:
            record = records[clip]
            cells = [record[k] for k in ("natural", "coordinated", "continuous")]
            if clip not in delivered or any(c not in ("通過", "待修", "待驗") for c in cells):
                raise ValueError(f"Invalid body review: {clip}")
            paths = [(source_dir / e).resolve() for e in strings(record["evidence"], clip)]
            if not paths or not all(path.is_file() for path in paths):
                raise ValueError(f"Missing body playback evidence: {clip}")
            links = [linked(path, out) for path in paths]
            state = "待修" if "待修" in cells else "待驗" if "待驗" in cells else "通過"
        passed += state == "通過"
        finding = records.get(clip, {}).get("finding", "")
        comment = " ".join(finding.splitlines()).replace("|", r"\|") if finding else "—"
        lines.append("| " + " | ".join([clip, *cells, state, " · ".join(links) or "—", comment]) + " |")
    return lines + ["", f"其他動作骨架通過 {passed}/{len(clips)}。", ""]


def art_sheet(basic, first, extended):
    headers = ("類別", "片段 ID", *ART_CRITERIA, "1× 實看範圍", "參照片段與時間", "問題幀及下一步", "裁定")
    lines = [f"## {ART_VERSION} 逐片段美術裁定", "",
             "基本動作、必要轉場及擴充動作逐 ID 獨立判讀。舊版通過只作歷史證據，不自動沿用。",
             "以同版全身景別 1× 實看完整動作及接回，循環跨首尾。記錄版本、格式、實看起訖與可回查證據。",
             "參照需列片段與時間碼。逐欄寫可見表現，問題列幀號與下一步，無問題也須註明。"
             "缺片、缺證或未實看均不得放行。", "",
             "| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for group, names in (("基本", first[:len(basic)]), ("必要轉場", first[len(basic):]), ("擴充", extended)):
        for name in names:
            lines.append("| " + " | ".join([group, name] + ["待驗"] * (len(headers) - 2)) + " |")
    return lines + ["", "## 舊判與技術證據", "",
                    f"以下保留既有判讀及來源卡結果，與 {ART_VERSION} 美術裁定分列。", ""]


def technical_sheet(first, extended, out):
    lines = ["## 第二梯次技術三欄", "",
             f"依賴{linked(out / FILES[0], out)}同 ID 的 {ART_VERSION} 美術裁定。技術通過不代替美術通過。"
             "美術未通過、版本不符或缺證均不得放行。",
             "換版回歸須核對採用版雜湊、原首末與受影響的姿勢、節奏及銜接。"
             "有變動須回第一表重驗，無變動也須附比對證據。",
             "基本動作和必要轉場的穿戴與事件沿用第一表原判，有變動時回查。"
             "不適用項須記錄依據。", "",
             "| 片段 ID | 首尾還原 | 穿戴與接觸 | 適用事件 | 第一表美術依賴 | 換版回歸證據 |",
             "|---|---|---|---|---|---|"]
    for name in first:
        lines.append(f"| {name} | 待驗 | 回查第一表 | 回查第一表 | 待驗 | 待驗 |")
    for name in extended:
        lines.append(f"| {name} | 待驗 | 待驗 | 待驗 | 待驗 | 待驗 |")
    return lines + [""]


def signed_sheet(text):
    checksum = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return text + f"<!-- generated SHA-256 {checksum} -->\n"


def publish(out, result):
    # Validate both outputs before touching either. Unmarked historical files may contain manual notes.
    for name in FILES:
        path = out / name
        if path.exists():
            current = path.read_text(encoding="utf-8")
            body, marker, _ = current.rpartition("<!-- generated SHA-256 ")
            if not marker or signed_sheet(body) != current:
                raise ValueError(f"保留既有或人工判讀檔案 {path}，請使用新的 --outdir。")
    out.mkdir(parents=True, exist_ok=True)
    for name, text in zip(FILES, result):
        (out / name).write_text(signed_sheet(text), encoding="utf-8")


def generate(card_path, out, handoff_path=None):
    card_path, out = Path(card_path).resolve(), Path(out).resolve()
    root = card_path.parent
    card = read(card_path)
    handroot = Path(handoff_path).resolve().parent if handoff_path else root
    hand = read(Path(handoff_path)) if handoff_path else {}
    if hand.keys() - {"basic", "native", "requested", "clips", "transitions", "showcase", "schedule", "basic_recheck", "motion_spec"}:
        raise ValueError("Unknown role handoff field")
    schedule = hand.get("schedule", {})
    if not isinstance(schedule, dict) or schedule.keys() - {"basic", "extended"} or any(
        not isinstance(v, str) or not v.strip() for v in schedule.values()
    ):
        raise ValueError("schedule must map basic or extended to a nonempty status")
    formats, sources = bound_formats(card, root, out, hand.get("native", {}), handroot)
    actual = set().union(*(clips for clips in formats.values() if clips is not None))
    motion = read(root / card["inventory"]).get("motion", {}) if card.get("inventory") else {}
    aliases = read(RUBRIC)["clip_aliases"]
    basic, assigned = BASIC.copy(), set()
    for name, profile in motion.items():
        if isinstance(profile, dict):
            profile = profile.get("profile", profile.get("type"))
        if profile == "cycle":
            profile = aliases.get(name)
        if profile in BASIC:
            if profile in assigned:
                raise ValueError(f"Ambiguous basic profile: {profile}")
            assigned.add(profile)
            basic[profile] = name
    overrides = hand.get("basic", {})
    if overrides.keys() - BASIC.keys():
        raise ValueError("Unknown basic profile")
    basic.update(overrides)
    if len(set(strings(list(basic.values()), "basic"))) != len(BASIC):
        raise ValueError("Each basic profile needs a distinct clip")
    detail = hand.get("clips", {})
    for name, entry in detail.items():
        if not isinstance(entry, dict) or entry.keys() - {"notes", "gaps", "fit", "evidence"}:
            raise ValueError(f"Invalid handoff for {name}")
        for k, value in entry.items():
            strings(value, f"{name}.{k}")
    rows = card.get("review", {})
    reviewed = {k[7:] for k in rows if k.startswith("motion/")}
    catalog = actual | reviewed | motion.keys() | detail.keys() | set(strings(hand.get("requested", []), "requested"))
    transitions = {}
    for name, endpoints in hand.get("transitions", {}).items():
        if len(strings(endpoints, name)) != 2:
            raise ValueError(f"{name} needs two endpoints")
        transitions[name] = endpoints
    body_source, body_dir, body_delivered = card, root, actual
    if hand.get("basic_recheck"):
        receipt = (handroot / hand["basic_recheck"]).resolve()
        recheck = read(receipt)
        body_source, body_dir = recheck, receipt.parent
        body_formats, _ = bound_formats(recheck, body_dir, out, recheck.get("native", {}), body_dir)
        body_delivered = set().union(*(v for v in body_formats.values() if v is not None))
        catalog.update(body_delivered)
    required = {}
    if "motion_spec" in hand:
        spec_path = (handroot / hand["motion_spec"]).resolve()
        spec = read(spec_path)
        for row in spec["actions"]:
            clip = row["id"]
            if not clip or clip in required:
                raise ValueError(f"Duplicate or empty required clip: {clip}")
            required[clip] = row
        if not required or not spec["revision"] or not spec["source"]:
            raise ValueError("Motion specification needs actions, a revision and a source")
        catalog.update(required)
    for name, (start, end) in PAIRS.items():
        if name in catalog:
            transitions.setdefault(name, [basic[start], basic[end]])
    catalog |= transitions.keys()
    first = list(basic.values())
    first.extend(name for name, pair in transitions.items() if set(pair) <= set(basic.values()) and name not in first)
    titles = {name: TITLES[key] for key, name in basic.items()}
    baseline = [k for k in rows if k.startswith(("motion.", "regression.", "clothes_only.", "body_only."))]
    showcase = set(strings(hand.get("showcase", ["Idle_Art"]), "showcase")) & catalog
    if showcase & set(first):
        raise ValueError("A basic motion cannot also be a showcase pose")
    extended = sorted(catalog - set(first) - showcase, key=str.casefold)
    result = []
    for tier, clips in enumerate((first, extended)):
        lines = ["# " + FILES[tier][:-3], "",
                 "基本五項與必要轉場驗完整動作及穿戴，其餘動作逐一驗身體骨架。" if tier == 0 else "本表收錄擴充動作的穿戴、穿模、接觸與功能驗收。身體骨架裁定見第一張。",
                 "", f"來源卡 {linked(card_path, out)} · {digest(card_path)}"]
        lines.append(f"片段盤點含待補項目。基本 {len(basic)} 項，基本轉場 {len(first)-len(basic)} 項，擴充 {len(extended)} 項，展示定格 {len(showcase)} 項。")
        if handoff_path:
            lines.append(f"角色交接 {linked(Path(handoff_path), out)} · {digest(Path(handoff_path))}")
        lines.append("")
        if not tier:
            lines.extend(art_sheet(basic, first, extended))
        else:
            lines.extend(technical_sheet(first, extended, out))
        if required:
            present = len(required.keys() & body_delivered)
            lines += ["## Drive 角色規格覆蓋", "",
                      f"規定 {len(required)} 段，現行模型已有 {present} 段，待交付 {len(required)-present} 段。"
                      f" [規格原文]({spec['source']}) · {linked(spec_path, out)}", "",
                      "同 ID 在第一張驗人體動作，在第二張按適用持握、武器、互動、穿模及事件複驗。基本動作既有穿戴結果保留。",
                      ""]
        if tier == 0:
            if "basic" in schedule:
                lines += ["第一梯次排程　" + schedule["basic"], ""]
            if hand.get("basic_recheck"):
                if set(recheck["clips"]) != set(first) or not recheck["assets"]:
                    raise ValueError("First-stage recheck must cover the assigned clips and models")
                lines += ["## 最新候選版主驗收", "", f"版本紀錄 {linked(receipt, out)}", ""]
                for name, sha in recheck["assets"].items():
                    model = receipt.parent / name
                    if digest(model) != sha:
                        raise ValueError(f"Recheck model SHA-256 mismatch: {name}")
                    lines.append(f"- {linked(model, out)} · {sha}")
                lines += ["", "| 動作或轉場 | 最新結果 | 證據 |", "|---|---|---|"]
                for clip in first:
                    record = recheck["clips"][clip]
                    paths = [(receipt.parent / e).resolve() for e in strings(record["evidence"], clip)]
                    if not paths or not all(p.is_file() for p in paths):
                        raise ValueError(f"Missing recheck evidence: {clip}")
                    links = " · ".join(linked(p, out) for p in paths)
                    lines.append(f"| {titles.get(clip, clip)} | {record['status']} | {links} |")
            lines.extend(body_summary(extended, body_delivered, body_source, body_dir, out))
            if hand.get("basic_recheck"):
                lines += ["以下保留來源卡綁定版本的逐項評分。", ""]
            lines.extend(basic_summary(card, basic, first[len(basic):], actual))
        else:
            state = schedule.get("extended", "未啟動")
            count = len(set(extended) & actual)
            lines += ["## 第二梯次排程", "", f"第二梯次{state}。"]
            if state == "未啟動":
                lines.append(f"{count} 個已交付擴充片段待排，保留既有證據。")
            else:
                lines.append(f"已交付擴充片段 {count} 個，既有證據附於各列。")
            if len(extended) > count:
                lines.append(f"另有 {len(extended)-count} 個已指定片段待交付。")
            lines.append("")
        if tier:
            lines += ["## 全動作首尾還原", "",
                      f"以{linked(out / FILES[0], out)}採用版本的各片段原首幀、原末幀分別對照。"
                      "重大基準缺失須登記並重驗受影響的第一梯次項目。", "",
                      "| 片段 ID | 起點 | 終點 | 對照證據 |", "|---|---|---|---|"]
            for clip in first + extended:
                status = "待驗" if clip in actual else "待交付"
                lines.append(f"| {clip} | {status} | {status} | |")
            lines += ["", "擴充動作另驗穿戴與接觸、適用的功能事件。", ""]
        lines += ["## 綁定資產", "", *sources, "", "## 逐片段工作表", ""]
        for clip in clips:
            lines += ["### " + clip + (f"（{titles[clip]}）" if clip in titles else ""), ""]
            if clip in required:
                spec_row = required[clip]
                lines += [f"規格 §{spec_row['section']}　{spec_row['description']}，{spec_row['frames']} 幀。"
                          + "　".join(str(v) for v in (spec_row.get('applicability'), spec_row.get('weapon'), spec_row.get('events')) if v), ""]
            if clip in transitions:
                lines.append("轉場　" + " → ".join(transitions[clip]))
                lines.append("")
            for name, inventory in formats.items():
                status = "未提供原生片段讀回" if inventory is None else ("有片段" if clip in inventory else "缺片段")
                lines.append(f"- {Path(name).name}　{status}")
            if clip not in actual:
                lines.append("- 已指定或登錄，已核模型未見交付。")
            lines.extend(review_details(card, "motion/" + clip, root, out))
            entry = detail.get(clip, {})
            if tier == 0 and not entry.get("fit"):
                lines.append("- 本片段貼合／碰撞　待核對片段專屬證據")
            for field, label in (("notes", "角色交接"), ("gaps", "專屬缺項"), ("fit", "本片段貼合／碰撞")):
                lines.extend(f"- {label}　{x}" for x in entry.get(field, []))
            lines.extend("- " + linked(handroot / ev, out, ev) for ev in entry.get("evidence", []))
            lines.append("")
        if tier and showcase:
            lines += ["## 展示定格（盤點參考）", "", "展示定格不計入任一梯次的動作分母。", ""]
            for clip in sorted(showcase):
                present = [Path(k).name for k, v in formats.items() if v is not None and clip in v]
                lines.append(f"- {clip}　" + ("、".join(present) or "已核模型未見"))
            lines.append("")
        lines += ["## 共通與混合評分基線", "",
                  f"完整評分、缺陷與依賴見 {linked(card_path, out)}。共通評分獨立於本表門檻。", ""]
        if tier == 0:
            lines.extend("- review/" + k for k in baseline)
        result.append("\n".join(lines) + "\n")
    publish(out, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("card", type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--handoff", type=Path, help="JSON: requested, clips, transitions, basic and native readbacks")
    args = parser.parse_args()
    generate(args.card, args.outdir, args.handoff)

