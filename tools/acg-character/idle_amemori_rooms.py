"""Retire verified idle trial listeners only. A dry run produces a plan for explicit review."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.request import urlopen

import psutil

from check_amemori_study import ROOT, MODEL, digest, load_index, require

POOL = ROOT / ".local"


def label(args):
    if args[1:3] == ["-B", "-u"]:
        if args[3:] in (["room9.py"], ["room10.py"], ["room11.py"]):
            return "c" + args[3][4:-3]
        if args[3:] in (["room.py", "c13"], ["room.py", "c14"], ["room.py", "c15"]):
            return args[-1]
    if len(args) == 4 and args[1:3] == ["-B", "room.py"] and re.fullmatch("c[0-9]+", args[-1]):
        return args[-1]


def scope():
    rows = load_index()
    protected = {"c8", "c150"} | {key.lower() for key in rows}
    completed = {row["folder"] for row in rows.values()}
    busy = set()
    for p in psutil.process_iter(["name", "pid", "cmdline"]):
        args = p.info["cmdline"] or []
        if p.pid == os.getpid() or p.info["name"] not in ("python.exe", "node.exe", "blender.exe"):
            continue
        if label(args) or args[1:] == ["-B", "-u", "room12.py"]:
            continue
        try:
            busy.add(Path(p.cwd()).resolve())
        except psutil.NoSuchProcess:
            pass
    with urlopen("http://127.0.0.1:19383/json/list", timeout=3) as response:
        tabs = [t["url"] for t in json.load(response) if t["type"] == "page"]
    return protected, completed, busy, tabs


def no_workers(p):
    console = (Path(os.environ["SystemRoot"]) / "System32/conhost.exe").resolve()
    return all(q.ppid() == p.pid and Path(q.exe()).resolve() == console for q in p.children(recursive=True))


def probe(p, state):
    protected, completed, busy, tabs = state
    args = p.cmdline()
    tag = label(args)
    require(p.name() == "python.exe" and Path(p.exe()).resolve() == Path(sys.executable).resolve(), "Interpreter")
    require(tag and tag not in protected, "Protected version")
    folder = Path(p.cwd()).resolve()
    require(folder.parent == POOL.resolve() and folder.name in completed and
            folder.name.startswith("amemori-") and (folder / tag).resolve().parent == folder, "Study root")
    require(folder not in busy and no_workers(p), "Active worker")
    port = 19874 + int(tag[1:])
    require(not any(":" + str(port) + "/" in t for t in tabs), "Open review tab")
    prefix, script, report, suffix = tag + "-room", "room.py", "review.md", ".log"
    if tag in ("c9", "c10", "c11"):
        prefix, script = "room" + tag[1:] + ("-fixed" if tag == "c11" else ""), args[-1]
        report, suffix = "chapter12.md", ".out"
    elif tag in ("c13", "c14"):
        prefix, suffix = "room-" + tag, ".out"
    stamp = folder / (prefix + ".pid")
    logs = [folder / (prefix + ext) for ext in (".err", suffix)]
    require(int(stamp.read_text(encoding="utf-8-sig")) == p.pid and
            abs(stamp.stat().st_mtime - p.create_time()) < 25, "PID receipt")
    require(f"ready {port}" in logs[1].read_text(encoding="utf-8-sig").splitlines(), "Port receipt")
    require((folder / report).is_file(), "Study unfinished")
    last = max(q.stat().st_mtime_ns for q in logs)
    require(time.time() - last / 1e9 > 7200, "Recent traffic")
    slot = folder / tag
    sha = digest(slot / MODEL)
    binding = json.loads((slot / "motion.json").read_bytes())["roles"]["amemori_sumiha"]
    require(sha == json.loads((slot / "build.json").read_bytes())["output"] == binding["sha256"], "Model pin")
    con = p.net_connections("inet")
    require(len(con) == 1 and con[0].status == psutil.CONN_LISTEN and
            tuple(con[0].laddr) == ("127.0.0.1", port), "Active or wrong connection")
    require(p.is_running() and no_workers(p) and max(q.stat().st_mtime_ns for q in logs) == last, "Active")
    return dict(tag=tag, pid=p.pid, created=p.create_time(), room=folder.name, port=port, last=last,
                glb=sha, script=digest(folder / script))


def audit(plan):
    state = scope()
    items, skips = [], []
    for p in psutil.process_iter(["name", "cmdline"]):
        tag = label(p.info["cmdline"] or [])
        if p.info["name"] != "python.exe" or not tag or tag in state[0]:
            continue
        try:
            items.append(probe(p, state))
        except (ValueError, KeyError, OSError, psutil.Error) as error:
            skips.append((tag, str(error)))
    items.sort(key=lambda r: r["port"])
    with plan.open("x", encoding="utf8") as f:
        json.dump(dict(items=items, kept=sorted(state[0]), skips=skips), f, indent=1)
    print("Eligible", [x["tag"] for x in items], "Skipped", skips, "Plan SHA256", digest(plan))


def retire(plan, sha):
    data = plan.read_bytes()
    require(hashlib.sha256(data).hexdigest() == sha, "Plan changed")
    items = json.loads(data)["items"]
    total = 0
    with plan.with_suffix(".results.jsonl").open("x", encoding="utf8") as log:
        for row in items:
            try:
                p = psutil.Process(row["pid"])
                require(probe(p, scope()) == row, "Changed since audit")
                size = p.memory_info().private
                p.terminate()
                p.wait(timeout=6)
                total += size
                result = dict(**row, stopped=True, private=size)
            except (OSError, KeyError, ValueError, psutil.Error) as error:
                result = dict(**row, stopped=False, error=str(error))
            print(json.dumps(result), file=log, flush=True)
    print(round(total / 1024**3, 2), "GiB in retired processes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="New JSON plan in the local Amemori study")
    parser.add_argument("--close-idle", metavar="PLAN_SHA256", help="Recheck and close the reviewed list")
    args = parser.parse_args()
    target = args.plan.resolve()
    require(target.parent.parent == POOL.resolve() and target.parent.name.startswith("amemori-")
            and target.suffix == ".json", "Expected a local Amemori plan")
    if args.close_idle:
        retire(target, args.close_idle)
    else:
        audit(target)

