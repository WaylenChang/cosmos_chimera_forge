"""Read-only decisions for the iterative character review workflow."""
import contextlib
import re
import io
import itertools
import json
from collections import Counter
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def labels(values, name):
    require(isinstance(values, list) and values and all(isinstance(v, str) and v.strip() for v in values)
            and len(set(values)) == len(values), f"Expected unique nonempty {name}")
    return values


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def verified(path, rubric, check):
    state = {}
    with contextlib.redirect_stdout(io.StringIO()):
        status = check(path, rubric, snapshot=state)
    return status, state


def cell_states(state, rubric, minimum):
    card = state["card"]
    for key in state["results"]:
        row = state["rows"][key]
        for dim, weight in row["weights"].items():
            if weight:
                cell = card["review"][key][dim]
                floor = minimum(state["policy"], rubric, key, row, dim)
                score = cell["score"]
                status = "pending"
                if score is not None and cell["evidence"] and cell["note"].strip():
                    status = "low" if score < floor else "passed"
                yield (key, dim), (status, score, floor, cell["finding"], row["parent"])


def progress(args, rubric, check, minimum):
    status, current = verified(args.card, rubric, check)
    cells = dict(cell_states(current, rubric, minimum))
    prior = {}
    if args.previous:
        migration = current["card"].get("migration", {})
        if migration and args.previous.resolve() == (args.card.parent / migration["source"]).resolve():
            from quality_gate import digest
            require(digest(args.previous) == migration["source_sha256"], "Migration source changed")
            old_path = args.card.parent / migration["previous_rubric"]
            previous = {}
            with contextlib.redirect_stdout(io.StringIO()):
                check(args.previous, load_json(old_path), snapshot=previous, rubric_path=old_path)
        else:
            _, previous = verified(args.previous, rubric, check)
        require(previous["card"]["scope"] == current["card"]["scope"], "Previous review scope differs")
        prior = dict(cell_states(previous, rubric, minimum))
    from quality_gate import adjustment_status
    from review_iterations import adjustment_ledger
    ledger = adjustment_ledger(args.card)
    states = adjustment_status(load_json(ledger)) if ledger.exists() else {}
    skipped = {item for item, state in states.items() if state["skip"]}
    print("已記錄調整副項", len(states), "本次排程跳過", ", ".join(sorted(skipped)) or "無")
    if not ledger.exists():
        print("尚無調整紀錄，首輪修改後使用 record-round")
    results = current["results"]
    passed = {key for key, (score, failed) in results.items() if score is not None and not failed}
    passed -= current["card"]["blocked_by"].keys()
    integrations = current["card"].get("pending_integration", {}).keys() & results.keys()
    defective = {key for key, (_, failed) in results.items() if failed}
    missing = {key for (key, _), cell in cells.items() if cell[0] == "pending"}
    missing.update(key for key in results if current["card"]["review"][key]["issues"] is None
                   or not current["card"]["reviewer"].strip())
    print(f"正式通過 {len(passed)}/{len(results)}")
    if args.previous:
        prior_passed = {key for key, (score, failed) in previous["results"].items() if score is not None and not failed}
        prior_passed -= previous["card"]["blocked_by"].keys()
        closed = sorted(passed - prior_passed)
        print("本輪新增結案", len(closed), "、".join(closed))
    else:
        print("本輪新增結案 未提供前版")
    for label, keys in (("已驗待整合", integrations), ("確認待修", defective),
                        ("缺證", missing), ("已跳過", skipped & results.keys())):
        print(f"{label} {len(keys)}", "、".join(sorted(keys)))
    available = [key for key, (grade, failed) in current["results"].items()
                 if (grade is None or failed) and key not in skipped and key not in integrations
                 and key not in current["card"]["blocked_by"]]
    print("可繼續驗收副項", ", ".join(available))
    functional = {"assembly", "temporal", "physics", "integrity"}
    print("功能缺陷與受阻項")
    for (key, dim), (_, score, floor, finding, _) in cells.items():
        if score is not None and score < floor and dim in functional:
            print(f"  {key}/{dim} {score}/{floor}  {finding}")
    print("其他未達門檻")
    for (key, dim), (_, score, floor, finding, _) in cells.items():
        if score is not None and score < floor and dim not in functional:
            print(f"  {key}/{dim} {score}/{floor}  {finding}")
    reported = {v[3] for v in cells.values() if v[1] is not None and v[1] < v[2]}
    print("副項未結紀錄與相依阻擋")
    for key in current["results"]:
        for issue in current["card"]["review"][key]["issues"] or []:
            if issue not in reported:
                print(f"  {key}  {issue}")
        if current["card"]["blocked_by"].get(key):
            print(f"  {key}  受阻於 {', '.join(current['card']['blocked_by'][key])}")
    print("本輪新增達標格" if args.previous else "已驗功能（本版快照）")
    for identity, (result, score, floor, _, _) in cells.items():
        earlier = prior.get(identity)
        if result == "passed" and ((args.previous and (not earlier or earlier[0] != "passed"))
                                   or (not args.previous and identity[1] in functional)):
            print(f"  {'/'.join(identity)} {score}/10")
    counts = Counter(val[0] for val in cells.values())
    missing = Counter(val[4] for val in cells.values() if val[0] == "pending")
    print("待補證主項", ", ".join(f"{k}={n}" for k, n in missing.most_common()))
    print(f"適用維度格 {len(cells)}　已達標 {counts['passed']}　低於門檻 {counts['low']}　待補證 {counts['pending']}")
    return status


def preflight(path):
    data = load_json(path)
    for key in ("item", "baseline", "candidate", "target", "worst_member", "worst_condition"):
        require(isinstance(data[key], str) and data[key].strip(), f"Missing {key}")
    require(data["baseline"] != data["candidate"], "Candidate and baseline must differ")
    expected = {("overall",), ("worst",)}
    require(isinstance(data["contacts"], list), "Expected direct contacts list")
    for pair in data["contacts"]:
        left, right = labels(pair["slots"], "slots")
        styles = pair["styles"]
        require(set(styles) == {left, right}, "Styles must cover both slots")
        cases = itertools.product(labels(styles[left], left), labels(styles[right], right), ("static", "worst_pose"))
        for a, b, pose in cases:
            expected.add((left, a, right, b, pose))
    seen = set()
    blocked = False
    for row in data["observations"]:
        case = tuple(row["case"])
        require(case in expected and case not in seen, f"Unexpected or duplicate observation {case}")
        seen.add(case)
        require(row["result"] in ("pass", "fail"), "Invalid observation result")
        require(isinstance(row["note"], str) and row["note"].strip(), "Missing comparative observation")
        for ref in labels(row["evidence"], "evidence paths"):
            require((path.parent / ref).is_file(), f"Missing evidence {ref}")
        if row["result"] == "fail":
            print("退回修正", case, row["note"])
            blocked = True
    for case in sorted(expected - seen):
        print("待早測", case)
    ready = not blocked and expected == seen
    print("可進正式驗收" if ready else "尚不可進正式驗收")
    return 0 if ready else 1


def reuse(path, rubric, check):
    record = load_json(path)
    dependencies = ("component", "material", "rig", "motion", "capture")
    states = {}
    for side in ("source", "candidate"):
        entry = record[side]
        card_path = (path.parent / entry["card"]).resolve()
        _, state = verified(card_path, rubric, check)
        card = state["card"]
        ref = entry["manifest"]
        require(ref in card["evidence"], f"{side}: dependency manifest must be registered")
        binding = load_json(card_path.parent / ref)
        require(binding["assets"] == card["assets"], f"{side}: manifest describes different assets")
        require(binding["evidence_sha256"] == record["evidence_sha256"], f"{side}: different evidence")
        values = binding["dependencies"]
        require(isinstance(values, dict) and set(values) == set(dependencies), f"{side}: incomplete dependencies")
        for key, value in values.items():
            require(isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value),
                    f"{side}: invalid dependency digest for {key}")
        states[side] = card, values
    source, before = states["source"]
    candidate, after = states["candidate"]
    require(source["scope"] == candidate["scope"], "Review scope differs")
    ref = record["evidence"]
    require(ref in source["evidence"] and source["evidence"][ref] == record["evidence_sha256"], "Original evidence is not registered")
    differences = [key for key in dependencies if before[key] != after[key]]
    if differences:
        print("重新取證", ", ".join(differences))
        return 1
    print("可沿用證據", ref, source["evidence"][ref])
    return 0


def retention(args, rubric, check):
    expired = [p.resolve() for p in args.expire]
    conflicts = set()
    for card_path in args.cards:
        _, state = verified(card_path, rubric, check)
        card = state["card"]
        paths = [card_path.resolve(), *((card_path.parent / name).resolve()
                 for name in (*card["assets"], *card["evidence"]))]
        conflicts.update(p for p in paths if any(p.is_relative_to(root) for root in expired))
    for p in sorted(conflicts):
        print("保留卡仍引用", p)
    if not conflicts:
        print("保留卡及其檔案已核對，可輪替指定路徑")
    return int(bool(conflicts))


def run(args, rubric, check, minimum):
    if args.command == "progress":
        return progress(args, rubric, check, minimum)
    if args.command == "preflight":
        return preflight(args.record)
    if args.command == "reuse":
        return reuse(args.record, rubric, check)
    return retention(args, rubric, check)
