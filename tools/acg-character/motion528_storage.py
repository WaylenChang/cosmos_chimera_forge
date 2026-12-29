"""Reclaim redundant generated room data without changing pinned file contents."""

from pathlib import Path
import argparse
import os
import hashlib
import json
import shutil
import time
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
BASE = (ROOT / "Art/_incoming/astraArt18/fitting").resolve()
OUT = ROOT / "Art/_incoming/motion528"
FILES = {
    "roen.glb",
    "yeh_chengxi.glb",
    "amemori_sumiha.glb",
    "original.bin",
    "alternate.bin",
} | {
    f"chr_{k}-{variant}.bin"
    for k in ("idle", "walk", "run")
    for variant in ("original", "alternate")
}


def check(ok, message):
    if not ok:
        raise RuntimeError(str(message))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def regular(base, p):
    check(
        p.is_file()
        and not p.is_symlink()
        and p.resolve() == p
        and p.is_relative_to(base),
        "unexpected room file " + str(p),
    )
    return p


def inventory():
    groups = defaultdict(list)
    for n in range(429, 523):
        folder = BASE / ("motion" + str(n))
        meta = folder / f"{n}.json"
        if not meta.is_file():
            continue
        pins = json.loads(regular(BASE, meta).read_bytes())["inputs"]
        for name in sorted(FILES.intersection(pins)):
            p = regular(BASE, folder / name)
            groups[name, pins[name]].append(p)
    return groups


def main(apply):
    check(BASE.is_relative_to(ROOT) and BASE.name == "fitting", "wrong scope")
    OUT.mkdir(exist_ok=True)
    groups = inventory()
    existing = shutil.disk_usage(BASE).free
    actions = []
    for (name, sha), members in groups.items():
        if len(members) < 2:
            continue
        original = max(members, key=lambda p: p.stat().st_nlink)
        check(digest(original) == sha, original)
        for p in members:
            if p.samefile(original) or p.stat().st_nlink != 1:
                continue
            check(digest(p) == sha and p.stat().st_size == original.stat().st_size, p)
            actions.append(
                dict(
                    keeper=str(original.relative_to(BASE)),
                    duplicate=str(p.relative_to(BASE)),
                    sha256=sha,
                    size=p.stat().st_size,
                )
            )
    print(
        "Rooms",
        len({p.parent for v in groups.values() for p in v}),
        "identical copies",
        len(actions),
        "bytes",
        sum(x["size"] for x in actions),
        flush=True,
    )
    record = OUT / ("apply" if apply else "plan")
    log = record.with_name(record.name + str(time.time_ns()) + ".json")
    report = dict(before=existing, actions=actions, applied=apply)
    log.write_text(json.dumps(report, indent=1))
    if not apply:
        return
    for i, r in enumerate(actions):
        p = regular(BASE, BASE / r["duplicate"])
        keep = regular(BASE, BASE / r["keeper"])
        check(
            p.parent != keep.parent
            and p.name == keep.name
            and p.name in FILES
            and p.stat().st_nlink == 1,
            p,
        )
        check(digest(p) == r["sha256"], "stale " + str(p))
        temp = p.with_name(p.name + ".link528")
        os.link(keep, temp)
        try:
            check(temp.samefile(keep) and digest(temp) == r["sha256"], temp)
            os.replace(temp, p)
        finally:
            if temp.exists() and temp.samefile(keep):
                temp.unlink()
        check(p.samefile(keep) and p.stat().st_size == r["size"], p)
        if (i + 1) % 50 == 0:
            print("consolidated", i + 1, flush=True)
    for (_, sha), members in groups.items():
        if len(members) > 1:
            check(
                digest(members[0]) == sha
                and all(p.samefile(members[0]) for p in members),
                members[0],
            )
    report.update(after=shutil.disk_usage(BASE).free, verified=True)
    log.write_text(json.dumps(report, indent=1))
    print(log.name, report["after"] - existing, "free delta")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true")
    main(parser.parse_args().apply)
