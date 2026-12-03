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
    p = commands.add_parser("record-round", help="Append a completed adjustment with its evidence")
    p.add_argument("card", type=Path)
    p.add_argument("item")
    p.add_argument("round")
    p.add_argument("result", choices=("improved", "no_improvement"))
    p.add_argument("--evidence", required=True, type=Path)
    p.add_argument("--note", required=True)
    p.add_argument("--alternative")
    p.add_argument("--reopen", help="Changed evidence, method or dependency justifying the first new attempt")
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


def record_round(args, rubric, check, status):
    with contextlib.redirect_stdout(io.StringIO()):
        check(args.card, rubric)
    if args.item not in read(args.card)["review"] or not args.note.strip():
        raise ValueError("Unknown item or missing comparison")
    if args.result == "no_improvement" and not (args.alternative or "").strip():
        raise ValueError("Record the cause and alternative approach")
    path = adjustment_ledger(args.card)
    evidence = args.evidence.resolve()
    with evidence.open("rb") as f:
        fingerprint = hashlib.file_digest(f, "sha256").hexdigest()
    row = dict(item=args.item, round=args.round, result=args.result,
               evidence=args.note, file=os.path.relpath(evidence, path.parent), sha256=fingerprint)
    if args.reopen is not None:
        row["reopen"] = args.reopen
    if args.alternative:
        row["alternative"] = args.alternative
    lock = path.with_suffix(".lock")
    lock.touch(exist_ok=False)
    try:
        ledger = read(path) if path.exists() else []
        if row not in ledger:
            ledger.append(row)
        states = status(ledger)
        tmp = staged_json(path, ledger)
        try:
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)
    finally:
        lock.unlink()
    print(args.item, states[args.item])
    return 0
