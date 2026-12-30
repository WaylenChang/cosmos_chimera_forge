"""Read-only audit of stopped three-version cast reviews. Never dispatch, delete or adopt.

This checks local receipts against each other. Remote freshness and worker liveness
require independent checks. The older fitted-rig queue uses audit_studio.py.
"""
import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

SLOTS = ("01_initial.glb", "02_best_views.glb", "03_final.glb")
CORE = {*SLOTS, "03_final.blend", "comparison.png", "index.html", "results.json", "intermediate.zip"}
REPORTS = {"alignment.html", "expressions.html", "expression-checks.zip",
           "playback.html", "playback-evidence.zip"}


def require(value, reason):
    if not value:
        raise ValueError(reason)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def digest(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)


def same(a, b, fields=("sha256", "bytes")):
    require(all(a[field] == b[field] for field in fields), f"Receipt mismatch for {a.get('name')}")


def index_assets(role, assets, expected):
    by_name = {}
    for row in assets:
        name = row["name"]
        require(name not in by_name and row["role"] == role, f"Duplicate or foreign asset {name}")
        require(all(row[x] and not row[x].startswith("local-") for x in ("parent", "id")),
                f"Provisional Drive identity for {name}")
        require(digest(row["sha256"]) and row["bytes"] > 0 and row.get("ok", True) is True,
                f"Invalid Drive record for {name}")
        by_name[name] = row
    require(set(by_name) == expected, f"Asset set differs by {sorted(set(by_name) ^ expected)}")
    require(len({x["parent"] for x in assets}) == 1, "Split review folder")
    return by_name


def stop_state(roles, closed, terminal, drain, board):
    done = {k for k, v in roles.items() if v["status"] == "done"}
    waiting = {k for k, v in roles.items() if v["status"] == "waiting"}
    require(len(done) + len(waiting) == len(roles) > 0, "Active, blocked or invalid role state")
    require(terminal["done"] == len(done) and terminal["closed"] is closed, "Inconsistent terminal")
    require(board["closed"] is closed, "Stale closure state")
    require(len(board["rows"]) == len(roles) and
            {r["id"]: r["status"] for r in board["rows"]} == {k: v["status"] for k, v in roles.items()},
            "Stale or duplicate roster entries")
    if terminal["status"] == "paused":
        require(drain and not closed and board["capacity"] == 0 and board["pausedByRequest"] and
                board["stoppedAt"] == terminal["at"],
                "Missing or stale user stop")
    elif terminal["status"] == "reset":
        require(closed and board["capacity"] == 0 and not board.get("pausedByRequest"),
                "Inconsistent reset")
    else:
        require(terminal["status"] == "complete" and not waiting and not board.get("pausedByRequest"),
                "Unexpected terminal status")
    return done, waiting


def supporting(base, role, record, first, play):
    root = base / "receipts"

    def receipt(suffix):
        return read(root / f"{role}.{suffix}.json")

    core = [x for x in first if x["role"] == role]
    legacy = bool(core)
    if not legacy:
        server = receipt("server")
        require(server["role"] == role and server["actor"] == record["folder"] and
                all(x["parent"] == server["folder"] for x in server["assets"]), "Role folder mismatch")
        core = server["assets"]
    playback = [x for x in play if x["role"] == role] or receipt("playback-server")
    assets = index_assets(role, core + playback + receipt("portraits-server") +
                          [receipt("alignment-server")], CORE | REPORTS)
    done = receipt("finished")
    require(done["approvedForRelease"] is False and set(done["files"]) == CORE, "Unexpected handoff")
    for name in CORE:
        same(assets[name], done["files"][name], ("sha256", "bytes", "id"))
    hashes = [assets[name]["sha256"] for name in SLOTS]
    face, view, decoded = receipt("portraits"), receipt("alignment"), receipt("decoded")
    require(face["id"] == view["role"] == decoded["role"] == role, "Role mismatch")
    require(view["slots"] == hashes == face["model"], "Report uses a different model triplet")
    require(face["report"] == assets["expressions.html"]["sha256"], "Stale portrait page")
    require(view["hash"] == assets["alignment.html"]["sha256"] and
            view["bytes"] == assets["alignment.html"]["bytes"] and
            view["review"] == receipt("best-view")["proof"], "Stale alignment page")
    require(decoded["comparisons"] > 0 and (decoded.get("slotHashes") == hashes or
            (legacy and "slotHashes" not in decoded)), "Unbound decoded comparison")
    retired, archive = receipt("portrait-retired"), receipt("archived")
    require(retired["role"] == role and retired["count"] == len(retired["copies"]) > 0,
            "Incomplete portrait retirement")
    same(assets["intermediate.zip"], archive["archive"], ("sha256", "bytes", "id"))
    require(archive["verified"] == archive["removed"] > 0, "Incomplete archive retirement")
    if not legacy:
        stage = root / f"{role}.staged.json"
        require(hashlib.sha256(stage.read_bytes()).hexdigest() == archive["proof"], "Stale archive proof")
        plan = read(stage)
        require(plan["role"] == role and not plan["unmatched"] and
                len(plan["matching"]) == archive["verified"], "Wrong retirement scope")
    require(not (base / role / "20261230_work").exists(), "Remaining local work directory")
    return assets, archive["verified"], bool(decoded["distinct"])


def leads(root, role, record, done, remote):
    short = role.removeprefix("chr_protagonist_")
    expected = {"01_initial_P2.glb", *SLOTS[1:], "index.html", "evidence.json", "comparison.png",
                f"{short}_prior_20261230.zip", f"{short}_review_20261230.zip"}
    assets = index_assets(role, [r for r in remote if r["role"] == role], expected)
    require(done["adoption"] is False and record["model"] == assets["01_initial_P2.glb"]["sha256"],
            "Lead adoption or source changed")
    delivered = done["delivered"] + done["archives"]
    require(len(delivered) == len(expected) and {r["name"] for r in delivered} == expected,
            "Incomplete lead handoff")
    for item in delivered:
        same(assets[item["name"]], item)
    for item in done["archives"]:
        label = Path(item["name"]).stem
        proof = read(root / f"{label}.json")
        same(item, proof)
        require(proof["verified"] and proof["paths"] == len(read(root / f"{label}.paths.json")),
                "Missing lead archive mapping")
    return assets


def reset_index(events):
    """Replay the recorded weekly window. Use a fixed epoch to prevent cumulative drift."""
    require(events, "Missing meter samples")
    first = previous = events[0]
    for i, row in enumerate(events):
        require(all(math.isfinite(row[k]) for k in ("at", "end", "used")) and
                row["at"] >= previous["at"] and 0 <= row["used"] <= 100, "Invalid quota sample")
        if (row["used"] < previous["used"] or row["end"] > first["end"] + 1 or
                row["at"] >= min(first["end"], previous["end"], row["end"])):
            return i
        previous = row
    return None


def audit(base):
    root = base / "receipts"
    state = read(base / "cycle.json")
    roles = state["roles"]
    dispatch = base / "dispatch"
    terminal = read(dispatch / "terminal.json")
    script = (base / "cast-data.js").read_text(encoding="utf-8").strip()
    require(script.startswith("window.renderCast(") and script.endswith(");"), "Unknown roster format")
    board = json.loads(script[len("window.renderCast("):-2], object_pairs_hook=unique)
    done, waiting = stop_state(roles, state["closed"], terminal,
                               (dispatch / "drain.request").is_file(), board)
    reset = reset_index(state["events"])
    require(state["closed"] == (reset is not None), "Quota history conflicts with closure flag")
    if terminal["status"] == "paused":
        events = (dispatch / "events.log").read_text(encoding="utf-8")
        _, marker, after = events.partition("USER DRAIN no further assignments")
        require(marker and "LAUNCH " not in after and "STOP paused" in after, "Check dispatch after drain")
    require(all(re.fullmatch("chr_[a-z0-9_]+", k) for k in roles), "Unexpected role ID")
    require(len(roles) == 80 and Counter(r["kind"] for r in roles.values()) ==
            {"lead": 3, "repair": 26, "new": 51}, "Check the December 30 inventory")
    for row in board["rows"]:
        if row["id"] in done:
            require(row.get("room") and row.get("delivery"), "Missing roster delivery")
            if roles[row["id"]]["kind"] != "lead":
                require(all(row.get(k) for k in ("alignment", "expressions", "playback")),
                        f"Missing report route for {row['id']}")
    require({p.name.split(".")[0] for p in root.glob("chr_*.finished.json")} == done,
            "Unreconciled completion receipts")
    first = read(root / "wave1-server.json")
    play = read(root / "playback-wave1.json")
    remote = [row for key in ("models", "evidence", "prior", "reviews")
              for row in read(root / f"drive-{key}.json")]
    seen, counts = set(), Counter()
    for role in sorted(done):
        try:
            record = roles[role]
            kind = record["kind"]
            handoff = read(root / f"{role}.finished.json")
            require(handoff["role"] == role and all(handoff[x] is True for x in ("remote", "checked", "sorted")),
                    "Missing completion checks")
            if kind == "lead":
                assets = leads(root, role, record, handoff, remote)
            else:
                require(kind in ("repair", "new"), "Unknown role type")
                assets, copies, different = supporting(base, role, record, first, play)
                counts["working_copies"] += copies
                counts["supporting_roles_with_decoded_changes"] += different
            best = read(root / f"{role}.best-view.json")
            require(best["best"] == assets[SLOTS[1]]["sha256"] and digest(best["proof"]) and
                    len(best["scores"]) == 4 and all(math.isfinite(v) and 0 <= v <= 1 for v in best["scores"]),
                    "Unverified best-view choice")
            for row in assets.values():
                require(row["id"] not in seen, "Duplicate remote file identity")
                seen.add(row["id"])
            counts[kind] += 1
        except (ValueError, KeyError, TypeError, OSError) as exc:
            raise ValueError(f"{role}: {exc}") from exc
    return dict(status=terminal["status"], completed=len(done), waiting=len(waiting),
                reset_index=reset,
                receipt_files=len(seen), **counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cycle", type=Path, help="Path to the cast-1230 cycle directory")
    try:
        print(json.dumps(audit(parser.parse_args().cycle), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Unverified: {error}")
