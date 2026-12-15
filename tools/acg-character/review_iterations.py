"""Migrate compatible character reviews and journal completed adjustments."""
import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


def add_commands(commands):
    p = commands.add_parser("migrate", help="Reassess changed criteria in a new sibling card")
    p.add_argument("source", type=Path)
    p.add_argument("card", type=Path)
    p.add_argument("--previous-rubric", type=Path, required=True)
    p.add_argument("--reassess", nargs="*", default=[])
    p.add_argument("--phase", choices=("all", "local", "publish"), default="local")
    p = commands.add_parser("pre-repair", help="Check stop conditions before editing; --begin saves the plan")
    p.add_argument("card", type=Path)
    p.add_argument("item")
    p.add_argument("defect")
    p.add_argument("round")
    p.add_argument("--method", required=True)
    p.add_argument("--condition", required=True)
    p.add_argument("--target", required=True)
    p.add_argument("--basis", type=Path, help="New evidence or changed dependency")
    p.add_argument("--reopen", help="Reason to reopen this skipped defect")
    p.add_argument("--begin", action="store_true")
    p = commands.add_parser("record-round", help="Append a completed adjustment with its evidence")
    p.add_argument("card", type=Path)
    p.add_argument("item")
    p.add_argument("round")
    p.add_argument("result", choices=("improved", "no_improvement"))
    p.add_argument("--evidence", required=True, type=Path)
    p.add_argument("--note", required=True)
    p.add_argument("--alternative")
    p.add_argument("--defect", required=True)
    p = commands.add_parser("contacts", help="Review a per-frame contact scan against classified evidence")
    p.add_argument("scan", type=Path)
    p.add_argument("--review", type=Path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def staged_json(path, obj):
    with NamedTemporaryFile(mode="w", encoding="utf8", dir=path.parent, delete=False) as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")
        return Path(f.name)


def migrate(args, rubric, check, inspection_rows, criteria, digest):
    from quality_gate import RUBRIC
    if args.source.resolve().parent != args.card.resolve().parent or args.card.exists():
        raise ValueError("Choose a new card in the original QA directory")
    previous = read(args.previous_rubric)
    state = {}
    with contextlib.redirect_stdout(io.StringIO()):
        check(args.source, previous, snapshot=state, rubric_path=args.previous_rubric)
    card = read(args.source)
    # A wording migration may carry scores only when scoring and inventory contracts match.
    stripped = copy.deepcopy(previous)
    for key, spec in stripped["items"].items():
        for field in ("criteria", "sources"):
            if field in spec and key in rubric["items"]:
                spec[field] = rubric["items"][key][field]
    if stripped != rubric:
        raise ValueError("Structural rubric change requires a fresh review")
    inv = read(args.source.parent / card["inventory"]) if "inventory" in card else {}
    rows = inspection_rows(rubric, card["items"], inv)
    affected = set(args.reassess)
    affected.update(k for k, spec in rows.items() if criteria(spec) != card["review"][k]["criteria"])
    if affected - rows.keys():
        raise ValueError("Unknown dependent review item")
    # Expand previously shared scores before resetting an affected member.
    for key in affected:
        row = copy.deepcopy(state["card"]["review"][key])
        row.update(criteria=criteria(rows[key]), issues=None)
        for dim in rows[key]["weights"]:
            if dim in row:
                row[dim].update(score=None, note="", evidence=[], finding="")
        card["review"][key] = row
        card["not_applicable"].pop(key, None)
    card["blocked_by"] = {k: [v for v in vs if v not in affected]
                          for k, vs in card["blocked_by"].items() if k not in affected and set(vs)-affected}
    card.update(rubric_sha256=digest(RUBRIC), phase=args.phase,
                migration={"source":args.source.name, "source_sha256":digest(args.source),
                           "previous_rubric":os.path.relpath(args.previous_rubric.resolve(), args.card.resolve().parent),
                           "reassess":sorted(affected)})
    tmp = staged_json(args.card, card)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            check(tmp, rubric)
        os.link(tmp, args.card)
    finally:
        tmp.unlink(missing_ok=True)
    print("移轉完成，待複判", ", ".join(sorted(affected)))
    return 0


def adjustment_ledger(card):
    base = card.resolve().parent
    local = base / "adjustment-rounds.json"
    qa = next((parent for parent in (base, *base.parents) if parent.name.lower() == "qa"), base)
    shared = qa / local.name
    if local != shared and local.exists():
        if shared.exists():
            raise ValueError("Conflicting adjustment ledgers; reconcile local and character QA history")
        return local
    return shared



def history(card):
    ledger = adjustment_ledger(card)
    return read(ledger) if ledger.exists() else []


def print_repair_table(card, state):
    from quality_gate import adjustment_status
    totals = adjustment_status(history(card))
    opened = state["card"].get("repair_defects", {})
    failed = {key for key, (_, bad) in state["results"].items() if bad}
    skipped = set()
    print("部位｜累計修正輪數｜缺陷｜連續無改善｜上輪修法與結果｜下一步")
    for item in sorted((totals.keys() | opened.keys() | failed) & state["results"].keys()):
        info = totals.get(item, {})
        defects = info.get("defects", {})
        names = opened.get(item, {})
        count = info.get("total", "未登錄")
        for defect in sorted(names.keys() | defects.keys()):
            record = defects.get(defect, {})
            last = record.get("last", {})
            stopped = record.get("skip", False)
            if stopped and defect in names:
                skipped.add((item, defect))
            step = "跳過此缺陷" if stopped else "先查 pre-repair"
            if defect not in names:
                step = "歷史紀錄"
            print(f"{item}｜{count}｜{defect} {names.get(defect, '')}｜{record.get('streak', '未登錄')}｜"
                  f"{last.get('method', '未登錄')} / {last.get('result', '未登錄')}｜{step}")
        if info.get("unassigned"):
            print(f"{item}｜{count}｜舊輪次未歸屬 {info['unassigned']}｜未知｜見原比較紀錄｜有依據才歸屬")
        if item in failed and not names:
            print(f"{item}｜{count}｜缺陷待定位｜未知｜未登錄｜先核對缺陷與證據")
    return skipped


def plan_path(ledger, item, defect, iteration):
    identity = json.dumps([item, defect, iteration], ensure_ascii=False).encode()
    return ledger.parent / "repair-plans" / (hashlib.sha256(identity).hexdigest() + ".json")


def stop_reason(plan, rounds):
    from quality_gate import adjustment_status
    state = adjustment_status(rounds).get(plan["item"], {}).get("defects", {}).get(plan["defect"], {})
    if bool(plan.get("reopen")) != bool(state.get("skip")):
        return "跳過後須說明新依據才能重開；其餘輪次不填 reopen"
    from quality_gate import STOP_AFTER
    def normalize(value):
        return " ".join(value.casefold().split())
    if state.get("streak", 0) >= STOP_AFTER - 1:
        basis = plan.get("basis_sha256")
        prior = [r for r in rounds if (r["item"], r.get("defect")) == (plan["item"], plan["defect"])]
        if not basis or any(basis in (r.get("basis_sha256"), r.get("sha256")) for r in prior):
            return "第三輪或重開前，須用 --basis 提供新對照或根因證據"
        if normalize(plan["method"]) == normalize(prior[-1].get("method", "")):
            return "請更換上一輪修法"
    for old in rounds:
        if (old["item"] == plan["item"] and old.get("observation") == plan["observation"]
                and old.get("defect") != plan["defect"]):
            return "同一觀察已有缺陷 ID，請沿用 " + old["defect"]
        if (old["item"], old.get("defect")) != (plan["item"], plan["defect"]):
            continue
        if old["round"] == plan["round"]:
            return "本缺陷本輪已登錄"
        if (normalize(old.get("method", "")) == normalize(plan["method"])
                and normalize(old.get("condition", "")) == normalize(plan["condition"])):
            if not plan.get("basis_sha256") or plan["basis_sha256"] in (old.get("basis_sha256"), old.get("sha256")):
                return "相同條件與修法已試過，缺少新依據"
    return None


def pre_repair(args, rubric, check):
    from quality_gate import digest, require, words
    state = {}
    if read(args.card).get("schema") == "compact-1":
        from compact_review import verify
        card = verify(args.card)
        state = {"card": card, "results": {k: (None, v["result"] == "fail") for k, v in card["review"].items()}}
    else:
        with contextlib.redirect_stdout(io.StringIO()):
            check(args.card, rubric, snapshot=state)
    card = state["card"]
    require(all(words(v) for v in (args.item, args.defect, args.round, args.method, args.condition, args.target)),
            "Missing defect, method, comparison condition or improvement target")
    names = card.get("repair_defects", {}).get(args.item, {})
    if args.defect not in names or not state["results"].get(args.item, (None, False))[1]:
        print("停止：先確認缺陷與證據並登錄穩定 ID")
        return 1
    row = card["review"][args.item]
    findings = {row["note"]} if card.get("schema") == "compact-1" else set(row["issues"] or [])
    findings.update(cell.get("finding") for cell in row.values() if isinstance(cell, dict))
    if names[args.defect] not in findings or args.item in card.get("blocked_by", {}):
        print("停止：缺陷缺少現行觀察，或仍有相依阻擋")
        return 1
    plan = dict(policy=3, item=args.item, defect=args.defect, round=args.round, method=args.method.strip(),
                condition=args.condition.strip(), target=args.target.strip(), before_assets=card["assets"],
                observation=names[args.defect])
    if args.basis:
        plan["basis_sha256"] = digest(args.basis)
        plan["basis_file"] = os.path.relpath(args.basis.resolve(), adjustment_ledger(args.card).parent)
    if args.reopen is not None:
        require(words(args.reopen), "Missing reason to reopen")
        plan["reopen"] = args.reopen.strip()
    ledger = adjustment_ledger(args.card)
    reason = stop_reason(plan, history(args.card))
    if reason:
        print("停止：" + reason)
        return 1
    if args.begin:
        path = plan_path(ledger, args.item, args.defect, args.round)
        path.parent.mkdir(exist_ok=True)
        tmp = staged_json(path, plan)
        try:
            try:
                os.link(tmp, path)
            except FileExistsError:
                require(read(path) == plan, "Round already prepared with a different plan")
        finally:
            tmp.unlink()
    print("可修正", args.item, args.defect, args.target)
    return 0


def record_round(args, rubric, check):
    from quality_gate import adjustment_status, digest, require, words
    card = read(args.card)
    if card.get("schema") == "compact-1":
        from compact_review import verify
        verify(args.card)
    else:
        with contextlib.redirect_stdout(io.StringIO()):
            check(args.card, rubric)
    require(args.item in card["review"] and words(args.note), "Unknown item or missing comparison")
    require(args.result != "no_improvement" or words(args.alternative), "Record the cause and alternative approach")
    path = adjustment_ledger(args.card)
    plan = read(plan_path(path, args.item, args.defect, args.round))
    require((plan["item"], plan["defect"], plan["round"]) == (args.item, args.defect, args.round),
            "Repair plan identity mismatch")
    if "basis_file" in plan:
        require(digest(path.parent / plan["basis_file"]) == plan["basis_sha256"], "Repair basis changed")
    row = dict(plan, result=args.result, after_assets=card["assets"], evidence=args.note, file=os.path.relpath(args.evidence.resolve(), path.parent),
               sha256=digest(args.evidence))
    if args.alternative:
        row["alternative"] = args.alternative
    lock = path.with_suffix(".lock")
    lock.touch(exist_ok=False)
    try:
        ledger = history(args.card)
        if row not in ledger:
            reason = stop_reason(plan, ledger)
            require(reason is None, reason)
            ledger.append(row)
            states = adjustment_status(ledger)
            tmp = staged_json(path, ledger)
            try:
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
        else:
            states = adjustment_status(ledger)
    finally:
        lock.unlink()
    print(args.item, args.defect, states[args.item]["defects"][args.defect])
    return 0
