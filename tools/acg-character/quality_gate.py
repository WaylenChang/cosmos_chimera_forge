"""Create and evaluate evidence-bound Blender character reviews."""
import argparse
import contextlib
import io
import hashlib
import json
import os
import sys
from pathlib import Path

RUBRIC = Path(__file__).resolve().parents[2] / ".agents/skills/blender-anime-character/references/quality-rubric.json"


POLICY = RUBRIC.with_name("quality-thresholds.json")


CLOSEOUT_PHASES = {
    "squat_fit": ("standing", "bottom", "rising"),
    "idle_cloth": ("stable", "outer_clearance", "no_jitter"),
    "attachment": ("prior_problem", "mount"),
}


def digest(path):
    with path.resolve().open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def words(value):
    return isinstance(value, str) and bool(value.strip())


def inventory(files, parent):
    result = {}
    for path in files:
        resolved = path.resolve()
        if resolved.drive.casefold() == parent.drive.casefold():
            name = Path(os.path.relpath(resolved, parent)).as_posix()
        else:
            name = resolved.as_posix()
        result[name] = digest(resolved)
    return result


DETAIL_GROUPS = {"wardrobe", "hair", "motion"}
PENDANT_LIMIT = 2


def inspection_rows(rubric, items, source):
    catalog = rubric["items"]
    rows = {item: catalog[item] for item in items if "parent" in catalog[item]}
    part_names = set()
    motion_profiles = set()
    require(isinstance(source, dict) and set(source) <= DETAIL_GROUPS.intersection(items), "Inventory outside review scope")
    for group, entries in source.items():
        if isinstance(entries, dict) and set(entries) == {"absent_reason"}:
            require(group != "motion" and words(entries["absent_reason"]), "Missing reason for absent parts")
            continue
        require(isinstance(entries, dict) and entries, f"{group}: list each part or clip")
        for name, kind in entries.items():
            require(words(name) and "/" not in name, "Invalid part or clip name")
            template = rubric["inventory_templates"][group]
            criteria = list(template["criteria"])
            sources = list(template["sources"])
            targets = dict(template.get("targets", {}))
            role = None
            if group == "wardrobe" and isinstance(kind, dict) and "role" in kind:
                require({"type", "role"} <= kind.keys() <= {"type", "role", "components"},
                        f"{name}: independent parts cannot be garment details")
                role = kind["role"]
                require(role in ("backpack", "pendant"), f"{name}: unknown independent part role")
                components = kind.get("components", [])
                require(isinstance(components, list) and all(words(p) for p in components)
                        and len(set(components)) == len(components)
                        and not set(components).intersection(entries.keys() | part_names),
                        f"{name}: invalid or reused independent part component")
                part_names.update(components)
                label = "背包" if role == "backpack" else "吊飾"
                criteria.append(f"獨立{label}，整件驗收。" + (" 包含：" + "、".join(components) if components else ""))
                kind = kind["type"]
            elif group == "wardrobe" and isinstance(kind, dict):
                require(set(kind) == {"type", "details"}, f"{name}: expected type and details")
                details = kind["details"]
                require(isinstance(details, list) and details and
                        all(words(part) and "/" not in part for part in details),
                        f"{name}: invalid garment details")
                require(len(set(details)) == len(details) and
                        not set(details).intersection(entries.keys() | part_names),
                        f"{name}: garment detail has multiple owners or a separate row")
                part_names.update(details)
                kind = kind["type"]
                members = "、".join(details)
                criteria.append(f"隨本件服裝核對附屬件的形狀與顏色：{members}。")
                for dim, label in (("geometry", "形狀"), ("color", "顏色")):
                    base = targets.get(dim, rubric["dimensions"][dim])
                    targets[dim] = f"{base} 同一衣件對照圖須涵蓋 {members} 的{label}。"
            require(isinstance(kind, str), f"{group}/{name}: invalid inspection type")
            if group == "motion":
                alias = rubric["clip_aliases"].get(name)
                if kind == "cycle" and alias is None:
                    continue
                profile = alias if kind == "cycle" else kind
                require(profile in rubric["clip_profiles"] and (alias is None or alias == profile),
                        f"{name}: invalid basic motion profile {profile}")
                require(profile not in motion_profiles, f"Select one action for basic motion {profile}")
                motion_profiles.add(profile)
                specialist = rubric["clip_profiles"][profile]
                if specialist.get("replace_cycle_criteria"):
                    criteria.clear()
                criteria.extend(specialist.get("criteria", []))
                targets.update(specialist.get("targets", {}))
                sources.extend(specialist.get("sources", []))
                bucket = profile
                kind = "cycle"
            else:
                require(kind in {"rigid", "flexible", "cloth"}, f"{group}/{name}: invalid inspection type")
                require(name not in part_names, f"{name}: assign one owning group to each part")
                part_names.add(name)
                bucket = kind
            weights = {**template["weights"], **rubric["part_weight_overrides"][kind]}
            rows[f"{group}/{name}"] = {**template, "parent": group, "name": name, "weights": weights,
                                      "criteria": criteria, "sources": sources, "bucket": bucket, "targets": targets, "role": role}
    for item, row in rows.items():
        weights = row["weights"]
        require(set(weights) == set(rubric["dimensions"]) and
                all(type(w) is int and 0 <= w <= 5 for w in weights.values()) and any(weights.values()),
                f"{item}: invalid dimension weights")
    return rows


def review_criteria(spec):
    criteria = list(spec["criteria"])
    if "when" in spec:
        criteria.append("適用條件：" + spec["when"])
    criteria.extend("查核章節：" + source for source in spec.get("sources", []))
    return criteria


def minimum(policy, rubric, key, row, dimension):
    overrides = policy.get("items", {}).get(key, {})
    if "bucket" in row:
        overrides = policy.get("parts", {}).get(row["parent"], {}).get(row["bucket"], {})
    value = overrides.get(dimension, rubric["passing"])
    require(type(value) is int and 0 < value <= rubric["maximum"], f"{key}/{dimension}: invalid minimum")
    return value


def configure_groups(card, path, base, rows):
    groups = json.loads(path.read_text(encoding="utf-8-sig"))
    require(isinstance(groups, dict) and groups, "Empty inspection groups")
    eligible = {key for key in rows if key.startswith(("hair/", "wardrobe/"))}
    seen = set()
    shared = {}
    for label, members in groups.items():
        require(words(label) and isinstance(members, list) and members and all(words(k) for k in members),
                "Invalid inspection group")
        require(len(set(members)) == len(members) and set(members) <= eligible - seen,
                f"{label}: unknown or duplicate member")
        require(len({rows[k]["parent"] for k in members}) == 1, f"{label}: mixed inventory categories")
        require(len(members) == 1 or not any(rows[k].get("role") for k in members),
                f"{label}: backpacks and pendants require individual review")
        seen.update(members)
        dimensions = dict.fromkeys(dim for k in members for dim, w in rows[k]["weights"].items() if w)
        shared[label] = {"checked_members": [], "dimensions": {
            dim: {"score": None, "note": "", "evidence": []} for dim in dimensions}}
    require(seen == eligible, "Grouping must cover every wardrobe and hair member once")
    bound = inventory([path], base)
    card["groups"] = next(iter(bound))
    card["evidence"].update(bound)
    card["group_review"] = shared
    return groups


def apply_groups(card, base, rows, rubric, policy):
    if "groups" not in card:
        require("group_review" not in card, "Unbound group review")
        return
    require(policy and card["groups"] in card["evidence"], "Unbound inspection groups")
    template = {"evidence": {}}
    groups = configure_groups(template, base / card["groups"], base, rows)
    shared = card["group_review"]
    require(isinstance(shared, dict) and shared.keys() == groups.keys(), "Group review mismatch")
    for label, members in groups.items():
        review = shared[label]
        checked = review["checked_members"]
        require(isinstance(checked, list) and all(words(k) for k in checked) and
                len(set(checked)) == len(checked) and set(checked) <= set(members), f"{label}: invalid coverage")
        exceptions = review.get("exceptions", {})
        require(isinstance(exceptions, dict) and set(exceptions) <= set(members), f"{label}: unknown exception member")
        for member, reasons in exceptions.items():
            applicable = {dim for dim, weight in rows[member]["weights"].items() if weight}
            require(isinstance(reasons, dict) and reasons and set(reasons) <= applicable
                    and all(words(reason) for reason in reasons.values()), f"{member}: invalid individual review reason")
        cells = review["dimensions"]
        require(cells.keys() == template["group_review"][label]["dimensions"].keys(), f"{label}: dimension mismatch")
        for dim, cell in cells.items():
            covered = cell.get("covered_members", checked)
            require(isinstance(covered, list) and all(words(k) for k in covered)
                    and len(set(covered)) == len(covered) and set(covered) <= set(checked),
                    f"{label}/{dim}: invalid member coverage")
            require(set(cell) - {"covered_members"} == {"score", "note", "evidence"} and isinstance(cell["note"], str)
                    and isinstance(cell["evidence"], list) and set(cell["evidence"]) <= card["evidence"].keys(),
                    f"{label}/{dim}: invalid shared evidence")
            require(cell["score"] is None or type(cell["score"]) is int and 0 <= cell["score"] <= rubric["maximum"],
                    f"{label}/{dim}: invalid shared score")
        for key in members:
            row = card["review"][key]
            # Explicit member scores and open findings always take precedence.
            for dim, weight in rows[key]["weights"].items():
                if not weight or dim in row:
                    continue
                cell = cells[dim]
                if key not in cell.get("covered_members", checked) or dim in exceptions.get(key, {}):
                    cell = {"score": None, "note": "", "evidence": []}
                floor = minimum(policy, rubric, key, rows[key], dim)
                require(cell["score"] is None or cell["score"] >= floor,
                        f"{key}/{dim}: record the below-minimum member as an individual exception")
                row[dim] = {**{k: cell[k] for k in ("score", "note", "evidence")}, "weight": weight, "minimum": floor, "finding": "",
                            "target": rows[key].get("targets", {}).get(dim, rubric["dimensions"][dim])}
            if key not in checked and not row["issues"]:
                row["issues"] = None


def create(args, rubric):
    full = args.items == ["all"]
    catalog = rubric["items"]
    items = list(catalog) if full else args.items
    require(words(args.scope) and len(items) == len(set(items)) and set(items) <= catalog.keys(), "Invalid scope or item list")
    items = [key for key, spec in catalog.items() if key in items or spec.get("parent") in items]
    parent = args.card.resolve().parent
    card = {
        "version": rubric["version"], "rubric_sha256": digest(RUBRIC), "scope": args.scope, "full": full, "items": items,
        "assets": inventory(args.assets, parent), "evidence": inventory(args.evidence, parent),
        "reviewer": "", "review": {}, "not_applicable": {}, "blocked_by": {}, "repair_defects": {},
    }
    card["phase"] = getattr(args, "phase", "local")
    source = {}
    if getattr(args, "inventory", None) is not None:
        bound = inventory([args.inventory], parent)
        card["evidence"].update(bound)
        card["inventory"] = next(iter(bound))
        source = json.loads(args.inventory.read_text(encoding="utf-8-sig"))
    policy = json.loads(POLICY.read_text(encoding="utf8"))
    card["policy_sha256"] = digest(POLICY)
    rows = inspection_rows(rubric, items, source)
    grouped = set()
    if getattr(args, "groups", None):
        groups = configure_groups(card, args.groups, parent, rows)
        grouped = {key for members in groups.values() for key in members}
    for item, criteria in rows.items():
        row = {"criteria": review_criteria(criteria), "issues": None}
        if item in grouped:
            row["issues"] = []
            card["review"][item] = row
            continue
        for dim, weight in criteria["weights"].items():
            if not weight:
                continue
            target = criteria.get("targets", {}).get(dim, rubric["dimensions"][dim])
            row[dim] = {"weight": weight, "minimum": minimum(policy, rubric, item, criteria, dim), "target": target, "score": None, "note": "", "evidence": [], "finding": ""}
        card["review"][item] = row
    with args.card.open("x", encoding="utf8") as stream:
        json.dump(card, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def check(card_path, rubric, explain=False, snapshot=None, *, rubric_path=RUBRIC, phase=None):
    card = json.loads(card_path.read_text(encoding="utf-8-sig"))
    require(card.get("version") == rubric["version"], "Earlier or unknown rubric version; create a new card and reassess the evidence")
    catalog = rubric["items"]
    # Historical cards bind their source chapter names as well as their scores.
    if rubric_path == RUBRIC and card["rubric_sha256"] != digest(RUBRIC):
        for name in ("quality-rubric-v8-original.json", "quality-rubric-v8-pre-routing.json"):
            archived = RUBRIC.with_name(name)
            if archived.is_file() and card["rubric_sha256"] == digest(archived):
                print("舊版章節複查，未驗證現行動作規則")
                return check(card_path, json.loads(archived.read_bytes()), explain, snapshot,
                             rubric_path=archived, phase=phase)
    require(card["rubric_sha256"] == digest(rubric_path), "Rubric changed; review again")
    phase = phase or card.get("phase", "all")
    require(phase in {"local", "publish", "all"}, "Invalid review phase")
    items = card["items"]
    require(words(card["scope"]) and type(card["full"]) is bool and isinstance(items, list) and items, "Missing scope")
    require(len(items) == len(set(items)) and set(items) <= catalog.keys(), "Scope and review items differ")
    require(not card["full"] or set(items) == set(catalog), "Incomplete full review")
    require(all(key in items for key, spec in catalog.items() if spec.get("parent") in items),
            "Missing checks for a selected review item")
    for kind in ("assets", "evidence"):
        files = card[kind]
        require(isinstance(files, dict) and files, f"No {kind}")
        for name, fingerprint in files.items():
            require(digest(card_path.parent / name) == fingerprint, f"File changed: {name}")

    source = {}
    if "inventory" in card:
        path = card["inventory"]
        require(isinstance(path, str) and path in card["evidence"], "Unbound inspection inventory")
        source = json.loads((card_path.parent / path).read_text(encoding="utf-8-sig"))
    rows = inspection_rows(rubric, items, source)
    require(set(rows) == set(card["review"]), "Missing or extra inspection rows")
    policy = {}
    if "policy_sha256" in card:
        require(card["policy_sha256"] == digest(POLICY), "Threshold policy changed; reassess the card")
        policy = json.loads(POLICY.read_text(encoding="utf8"))
    profiles = card.get("closeout_profiles", {})
    require(isinstance(profiles, dict) and profiles.keys() <= rows.keys()
            and all(isinstance(v, str) and v in CLOSEOUT_PHASES for v in profiles.values()), "Invalid closeout profiles")
    apply_groups(card, card_path.parent, rows, rubric, policy)
    pending = DETAIL_GROUPS.intersection(items) - source.keys()
    if "motion" in items:
        covered = {row["bucket"] for row in rows.values() if row.get("parent") == "motion" and "bucket" in row}
        missing_profiles = rubric["clip_profiles"].keys() - covered
        if missing_profiles:
            pending.add("motion")
            print("待補基本動作", ", ".join(sorted(missing_profiles)))
    passed = not pending
    pendants = [row["name"] for row in rows.values() if row.get("role") == "pendant"]
    if len(pendants) > PENDANT_LIMIT:
        print(f"吊飾數量未通過：{len(pendants)} 件，上限 {PENDANT_LIMIT} 件。", "、".join(pendants))
        passed = False
    if pending:
        print("待補逐項清單", ", ".join(sorted(pending)))
    exclusions = card["not_applicable"]
    require(isinstance(exclusions, dict) and set(exclusions) <= rows.keys(), "Invalid exclusions")
    findings = set()
    results = {}
    dependencies = card["blocked_by"]
    require(isinstance(dependencies, dict) and set(dependencies) <= rows.keys(), "Unknown blocked row")
    defects = card.get("repair_defects", {})
    require(isinstance(defects, dict) and defects.keys() <= rows.keys(), "Unknown repair item")
    for item, names in defects.items():
        require(isinstance(names, dict) and names and all(words(k) and words(v) for k, v in names.items())
                and len(set(names.values())) == len(names), f"{item}: register each defect once")
    integrations = card.get("pending_integration", {})
    require(isinstance(integrations, dict) and integrations.keys() <= rows.keys(),
            "Unknown pending integration item")
    for key, stage in integrations.items():
        require(key not in exclusions and isinstance(stage, dict) and words(stage.get("coverage")),
                f"{key}: integration needs reviewed coverage")
        for field in ("outputs", "readback"):
            refs = stage.get(field)
            require(isinstance(refs, list) and refs and all(isinstance(ref, str) and ref in card["evidence"] for ref in refs),
                    f"{key}: bind integration {field} to evidence")
        require(set(stage["outputs"]).isdisjoint(stage["readback"]), f"{key}: separate outputs and readback")
    for item in rows:
        row = card["review"][item]
        issues = row["issues"]
        require(issues is None or (isinstance(issues, list) and all(map(words, issues))), f"{item}: invalid issues")
        missing = issues is None or not words(card["reviewer"]) or item in integrations
        if item in integrations:
            print(f"{item}　已驗待整合　{integrations[item]['coverage']}")
        failed = bool(issues)
        require(row["criteria"] == review_criteria(rows[item]), f"{item}: criteria mismatch")
        active = {dim: w for dim, w in rows[item]["weights"].items() if w}
        weighted_sum = 0
        require(set(row) == {"issues", "criteria", *active}, f"{item}: dimensions mismatch")
        for dim, weight in active.items():
            cell = row[dim]
            require(type(cell["weight"]) is int and cell["weight"] == weight, f"{item}/{dim}: weight mismatch")
            require(cell["target"] == rows[item].get("targets", {}).get(dim, rubric["dimensions"][dim]), f"{item}/{dim}: rubric mismatch")
            score = cell["score"]
            require(score is None or (type(score) is int and 0 <= score <= rubric["maximum"]), f"{item}/{dim}: invalid score")
            if score is not None:
                weighted_sum += score * weight
            refs = cell["evidence"]
            require(isinstance(refs, list) and set(refs) <= card["evidence"].keys(), f"{item}/{dim}: unknown evidence")
            missing |= score is None or not words(cell["note"]) or not refs
            floor = minimum(policy, rubric, item, rows[item], dim)
            if policy:
                require(type(cell.get("minimum")) is int and cell["minimum"] == floor, f"{item}/{dim}: minimum mismatch")
            else:
                require("minimum" not in cell, "Missing threshold policy")
            low = score is not None and score < floor
            finding = cell["finding"]
            require(isinstance(finding, str) and (low or not finding.strip()), f"{item}/{dim}: unexpected finding")
            if low:
                missing |= not words(finding)
                if words(finding):
                    identity = finding.strip().casefold()
                    require(identity not in findings, f"{item}/{dim}: duplicate finding {finding}")
                    findings.add(identity)
            failed |= low
        if explain and item not in exclusions:
            gaps = []
            if issues is None:
                gaps.append("缺失欄未審")
            if not words(card["reviewer"]):
                gaps.append("缺審查人")
            for dim in active:
                cell = row[dim]
                fields = [label for label, absent in (("評分", cell["score"] is None),
                          ("觀察", not words(cell["note"])), ("證據", not cell["evidence"])) if absent]
                if fields:
                    gaps.append(f"{dim} 缺{'、'.join(fields)}")
            if gaps:
                print(f"{item}　待補　" + "；".join(gaps))
            terms = [f"{dim}={row[dim]['score'] if row[dim]['score'] is not None else '待評'}×{w} (門檻 {minimum(policy, rubric, item, rows[item], dim)})"
                     for dim, w in active.items()]
            print(f"{item}　維度明細　" + " + ".join(terms) + f"　權重合計 {sum(active.values())}")
        if item == "delivery.publish" and phase == "local":
            print("delivery.publish　留待發布後核對")
            continue
        if item == "delivery.publish" and phase == "publish":
            require(item not in exclusions, "Publication verification cannot exclude delivery.publish")
        if item in exclusions:
            exclusion = exclusions[item]
            require(rows[item].get("when") and isinstance(exclusion, dict)
                    and words(exclusion.get("reason")) and words(card["reviewer"]),
                    f"{item}: only conditional checks can be excluded with a reviewed reason")
            refs = exclusion.get("evidence")
            require(isinstance(refs, list) and refs and set(refs) <= card["evidence"].keys(),
                    f"{item}: exclusion needs registered evidence")
            require(not issues and all(row[d]["score"] is None for d in active),
                    f"{item}: exclusion conflicts with scores or open issues")
            print(f"{rows[item]['name']}　不適用　{exclusion['reason']}")
            continue
        grade = weighted_sum / sum(active.values())
        if policy and all(row[dim]["score"] is not None for dim in active):
            failed |= grade < policy["item_minimum"]
        results[item] = (None if missing else grade, failed)
        passed &= not (failed or missing)

    if snapshot is not None:
        snapshot.update(card=card, rows=rows, results=results, policy=policy)

    for item, owners in dependencies.items():
        require(item in results and isinstance(owners, list) and owners and
                all(isinstance(owner, str) and owner != item and owner in results and results[owner][1]
                    for owner in owners), f"{item}: blocked_by must reference a distinct independently failed row")

    for item, (score, failed) in results.items():
        report_grade(item, score, failed, dependencies.get(item, []))
    for parent in items:
        if "parent" in catalog[parent]:
            continue
        children = {key: rows[key] for key in results if rows[key]["parent"] == parent}
        missing = parent in pending or any(results[k][0] is None for k in children)
        if not children and not missing:
            print(f"{catalog[parent]['name']}　無適用副項")
            continue
        total = 0
        weight = 0
        buckets = {}
        for key, spec in children.items():
            score = results[key][0]
            if score is None:
                continue
            if "bucket" in spec:
                buckets.setdefault(spec["bucket"], []).append(score)
            else:
                total += spec["share"] * score
                weight += spec["share"]
        if explain:
            for key, spec in children.items():
                if "bucket" not in spec:
                    print(f"{parent}　副項 {key}　權重 {spec['share']}")
                else:
                    print(f"{parent}　清單 {spec['bucket']}　成員 {key}")
        if buckets:
            # Keep the inventory share fixed regardless of mesh or clip counts.
            group_mean = sum(sum(vals) / len(vals) for vals in buckets.values()) / len(buckets)
            share = rubric["inventory_templates"][parent]["share"]
            if explain:
                for bucket, values in buckets.items():
                    print(f"{parent}　{bucket} 已評 {len(values)} 件　類別平均 {sum(values) / len(values):.2f}/10")
                print(f"{parent}　已評清單類別 {len(buckets)}　清單整體權重 {share}")
            total += share * group_mean
            weight += share
        if explain and not missing:
            print(f"{parent}　加權總和 {total:.4f}／有效權重 {weight}")
        failed = any(results[k][1] for k in children)
        blockers = sorted({owner for k in children for owner in dependencies.get(k, [])})
        report_grade(catalog[parent]["name"], None if missing else total / weight, failed, blockers)
    require(phase != "publish" or "delivery.publish" in results, "Publication row missing")
    print(card["scope"], {"local":"本機階段", "publish":"含發布讀回", "all":""}[phase], "驗收成功" if passed else "未通過")
    return 0 if passed else 1


def report_grade(label, score, failed, blockers):
    status = []
    if failed:
        status.append("待修")
    if score is None:
        status.append("待補證")
    if blockers:
        status.append("受阻於 " + ", ".join(blockers))
    grade = "待補證" if score is None else f"{score:.2f}/10"
    print(f"{label}　{'、'.join(status) or '通過'}　加權分 {grade}")


def regroup(args, rubric):
    with contextlib.redirect_stdout(io.StringIO()):
        check(args.source, rubric)
    card = json.loads(args.source.read_text(encoding="utf-8-sig"))
    require("groups" not in card, "Use an individual review as the source")
    base = args.source.resolve().parent
    dest = args.card.resolve().parent
    def relocated(name):
        path = (base / name).resolve()
        return Path(os.path.relpath(path, dest)).as_posix() if path.drive.casefold() == dest.drive.casefold() else path.as_posix()
    require("inventory" in card, "Grouping requires a bound inventory")
    source = json.loads((base / card["inventory"]).read_text(encoding="utf-8-sig"))
    rows = inspection_rows(rubric, card["items"], source)
    for field in ("assets", "evidence"):
        card[field] = {relocated(k): v for k, v in card[field].items()}
    card["inventory"] = relocated(card["inventory"])
    for exclusion in card["not_applicable"].values():
        exclusion["evidence"] = [relocated(k) for k in exclusion["evidence"]]
    for stage in card.get("pending_integration", {}).values():
        for field in ("outputs", "readback"):
            stage[field] = [relocated(k) for k in stage[field]]
    groups = configure_groups(card, args.groups, dest, rows)
    grouped = {key for members in groups.values() for key in members}
    policy = json.loads(POLICY.read_text(encoding="utf8"))
    card["policy_sha256"] = digest(POLICY)
    for key, row in card["review"].items():
        for dim in list(row.keys() - {"issues", "criteria"}):
            cell = row[dim]
            cell["evidence"] = [relocated(k) for k in cell["evidence"]]
            cell["minimum"] = minimum(policy, rubric, key, rows[key], dim)
            if cell["finding"] and cell["score"] is not None and cell["score"] >= cell["minimum"]:
                row["issues"] = list(dict.fromkeys([*(row["issues"] or []), cell["finding"]]))
                cell["finding"] = ""
            if key in grouped and cell["score"] is None and not any(cell[k] for k in ("note", "evidence", "finding")):
                del row[dim]
        if key in grouped and row["issues"] is None:
            row["issues"] = []
    with args.card.open("x", encoding="utf8") as stream:
        json.dump(card, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


STOP_AFTER = 3


def adjustment_status(rounds):
    """Replay one character's completed adjustment rounds in production order."""
    require(isinstance(rounds, list), "Expected a chronological list of adjustments")
    states = {}
    seen = set()
    rounds_by_item = {}
    for row in rounds:
        item, iteration = row["item"], row["round"]
        require(words(item) and words(iteration) and words(row["evidence"]), "Missing adjustment identity or evidence")
        defect = row.get("defect")
        require(defect is None or words(defect), "Missing defect ID")
        identity = (item, defect, iteration)
        require(identity not in seen, "Duplicate adjustment round for defect")
        seen.add(identity)
        require(row["result"] in ("improved", "no_improvement"), "Unknown adjustment outcome")
        state = states.setdefault(item, {"total": 0, "unassigned": 0, "defects": {}})
        iterations = rounds_by_item.setdefault(item, set())
        iterations.add(iteration)
        state["total"] = len(iterations)
        if defect is None:
            state["unassigned"] += 1
            continue
        previous = state["defects"].get(defect, {})
        count = previous.get("streak", 0)
        if "reopen" in row:
            require(count >= STOP_AFTER and words(row["reopen"]), f"{item}/{defect}: invalid reopening")
            count = 0
        # Replay old four-round journals. New writes go through stop_reason.
        require(count < (STOP_AFTER if row.get("policy") == 3 else 4), f"{item}/{defect}: already skipped")
        count = 0 if row["result"] == "improved" else count + 1
        state["defects"][defect] = {"streak": count, "skip": count >= STOP_AFTER, "last": row}
    return states



def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("card", type=Path)
    init.add_argument("--scope", required=True)
    init.add_argument("--phase", choices=("local","publish","all"), default="local")
    init.add_argument("--inventory", type=Path, help="JSON inventory of individual layers, parts and motion cycles")
    init.add_argument("--groups", type=Path, help="JSON group names mapped to inventory member IDs")
    init.add_argument("--items", nargs="+", required=True)
    for name in ("assets", "evidence"):
        init.add_argument("--" + name, type=Path, nargs="+", required=True)
    grouped = commands.add_parser("regroup", help="Carry an individual review into a new grouped card")
    grouped.add_argument("source", type=Path)
    grouped.add_argument("card", type=Path)
    grouped.add_argument("--groups", required=True, type=Path)
    attempts = commands.add_parser("adjustments", help="Show which items to skip for this character")
    attempts.add_argument("ledger", type=Path)
    checker = commands.add_parser("check")
    checker.add_argument("card", type=Path)
    checker.add_argument("--phase", choices=("local","publish","all"))
    checker.add_argument("--explain", action="store_true", help="Show dimension weights, parent shares and inventory groups")
    commands.add_parser("catalog", help="List item IDs, applicability and source sections")
    progress = commands.add_parser("progress", help="Report functional findings, newly passed cells and remaining coverage")
    progress.add_argument("card", type=Path)
    progress.add_argument("--previous", type=Path)
    preflight = commands.add_parser("preflight", help="Check candidate observations before full validation")
    preflight.add_argument("record", type=Path)
    preflight.add_argument("--card", type=Path, help="Use the item closeout profile bound to this card")
    reuse = commands.add_parser("reuse", help="Verify evidence dependencies against two bound review cards")
    reuse.add_argument("record", type=Path)
    retention = commands.add_parser("retention", help="Check retained cards against proposed cleanup paths without deleting files")
    retention.add_argument("--cards", type=Path, nargs="+", required=True)
    retention.add_argument("--expire", type=Path, nargs="+", required=True)
    from review_iterations import add_commands
    add_commands(commands)
    from compact_review import add_review, review
    add_review(commands)
    args = parser.parse_args()
    try:
        if args.command == "review":
            return review(args)
        if args.command == "adjustments":
            statuses = adjustment_status(json.loads(args.ledger.read_text(encoding="utf-8-sig")))
            print(json.dumps(statuses, ensure_ascii=False, indent=2))
            return 0
        rubric = json.loads(RUBRIC.read_text(encoding="utf8"))
        if args.command == "migrate":
            from review_iterations import migrate
            return migrate(args, rubric, check, inspection_rows, review_criteria, digest)
        if args.command == "pre-repair":
            from review_iterations import pre_repair
            return pre_repair(args, rubric, check)
        if args.command == "record-round":
            from review_iterations import record_round
            return record_round(args, rubric, check)
        if args.command == "contacts":
            from contact_review import command
            return command(args)
        if args.command in {"progress", "preflight", "reuse", "retention"}:
            from review_workflow import run
            return run(args, rubric, check, minimum)
        if args.command == "regroup":
            regroup(args, rubric)
            return 0
        if args.command == "catalog":
            policy = json.loads(POLICY.read_text(encoding="utf8"))
            print("預設維度門檻", rubric["passing"], "副項加權最低分", policy["item_minimum"])
            for owner, floors in policy["items"].items():
                print("項目門檻", owner, floors)
            for family, profiles in policy["parts"].items():
                for profile, floors in profiles.items():
                    print("逐件或動作門檻", family, profile, floors)
            for key, spec in rubric["items"].items():
                print(key, spec["name"], f"占比權重 {spec['share']}" if "parent" in spec else "主項彙總",
                      spec.get("when", ""), *spec.get("sources", []), sep="　")
                if "parent" in spec:
                    print("  維度權重", " ".join(f"{dim}={w}" for dim, w in spec["weights"].items()))
            for key, spec in rubric["inventory_templates"].items():
                print(f"{key}/<ID>", f"逐件／片段分組權重 {spec['share']}")
                kinds = ["cycle"] if key == "motion" else ["rigid", "flexible", "cloth"]
                examples = inspection_rows(rubric, [key], {key: {kind: kind for kind in kinds}})
                for row in examples.values():
                    print(" ", row["bucket"], " ".join(f"{dim}={w}" for dim, w in row["weights"].items()))
            print("片段功能", *rubric["clip_profiles"], "cycle")
            return 0
        if args.command == "init":
            create(args, rubric)
            return 0
        state = {}
        result = check(args.card, rubric, explain=args.explain, phase=args.phase, snapshot=state)
        from review_iterations import print_repair_table
        print_repair_table(args.card, state)
        return result
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Invalid review: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
