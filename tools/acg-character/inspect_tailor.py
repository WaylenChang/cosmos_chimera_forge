"""Check one archived Tailor run without writing, polling or launching the room."""
import argparse
import json
import math
from collections import Counter

from check_astra22 import ROLES, load, require, sha
from paint_release import BASE, PIN

SCRIPTS = {
    34: ("136d6788041ce97cadb43d01e6663325af5252e4d8f54750500a0509bcb768a7",
         "85b7821f108ad44afe65f9c8fae43534817c7fb9158e411a2e5d9bdb36e088a6",
         "e4ea9d37e77e5fbe82f69c114244f05c67210731028f5b3ead5f0fec90113227"),
    35: ("276e29fabbdad73d5ed61623bc83ca2188abe2849f700b7c94c491be1159aea6",
         "69e77a473e38f60b5dea34de53a36a87097c94780bbe60e26f278f2fa52d99d1",
         "68178cc4dd84b95842be80f7d9bc187f050dc7238aec4591debeffb62c5c2f46"),
}
STYLES = ("original", "alternate")
TOTAL = len(ROLES) * len(STYLES) * 158


def pins(version):
    release = load(PIN)
    files = dict(zip(("studio.js", "audit.cjs", "audit.js"), SCRIPTS[version], strict=True))
    files.update({r + ".glb": release[r + "-astra_fit.glb"] for r in ROLES})
    return files


def finite(x):
    return type(x) in (float, int) and math.isfinite(x) and x >= 0


def fit_flags(sample, role):
    if role == "amemori_sumiha":
        for field in ("widths", "open"):
            values = sample[field]
            require(len(values) == 2 and all(map(finite, values)), field)
        return {"sleeve"} if min(sample["widths"]) < 25 or min(sample["open"]) < 75 else set()
    for field in ("contact", "cloth"):
        sides = sample[field]
        require(len(sides) == 2 and all(len(s) == 5 and all(map(finite, s)) for s in sides), field)
    require(isinstance(sample["results"], dict), "Missing crossing probe")
    flags = {"crossing"} if sample["results"] else set()
    if any(min(s) > 10 or max(s) > 20 for s in sample["cloth"]):
        flags.add("clearance")
    return flags


def check_sample(row, version, fps):
    history = row["history"]
    duration = row["D"]
    require(finite(duration) and duration > 0, "Invalid duration")
    steps = max(3, math.ceil(duration * 30))
    stop = math.floor(steps * .63 + .5)
    require(row["step"] == steps * fps // 30 and row["stop"] == stop * fps // 30
            and abs(row["t"] - duration * stop / steps) < 1e-6, "Invalid stop clock")
    require(row["fps"] == fps and len(history) == 2 * fps, "Hold duration")
    require(all(len(p) == 2 and all(map(finite, p)) for p in history), "Invalid travel")
    tail = max(p[1] for p in history[-math.ceil(fps / 4):])
    require(row["tail"] == tail and row["peak"] == max(p[0] for p in history), "Travel summary")
    require(len(set(row["names"])) >= 6 and len({j["name"] for j in row["joins"]}) >= 2,
            "Missing attachment probes")
    flags = {f"settle{fps}"} if tail > 3 / fps else set()
    for j in row["joins"]:
        low, high = j["min"], j["max"]
        require(finite(high) and finite(low) and high >= low, "Invalid join")
        if high - low > 2 or (j["name"] != "Handle.001" and high > 3):
            flags.add("join")
        if row["role"] == "roen" and abs(high - 2) > .5:
            flags.add("fold")
    if version == 35:
        require(len(row["fit"]) == 6, "Missing fit snapshots")
        for sample in row["fit"]:
            flags.update(fit_flags(sample, row["role"]))
    return flags


def expected(directory, count):
    for role in ROLES:
        if count <= 0:
            return
        catalog = load(directory / (role + ".json"))
        names = [item[1] for item in catalog]
        require(len(catalog) == len(set(names)) == 158 and "chr_run" in names, role)
        for i in sorted(range(158), key=lambda k: names[k] != "chr_run"):
            for style in STYLES:
                yield role, style, i, names[i], catalog[i][2]
                count -= 1
                if not count:
                    return


def validate(row, identity, version):
    key = "-".join(map(str, identity[:3]))
    fields = ("role", "style", "index", "clip", "D")
    require(row["key"] == key and tuple(row[k] for k in fields) == identity, "Expected " + key)
    flags = check_sample(row, version, 30)
    if row["clip"] == "chr_run":
        fine = row["fine"]
        require(tuple(fine[k] for k in fields) == identity and abs(fine["t"] - row["t"]) < 1e-6,
                "Mismatched stop " + key)
        flags.update(check_sample(fine, version, 60))
    return flags


def snapshot(version, frames=False):
    root = BASE / f"tailor{version}"
    directory = root / f"all{version}"
    files = pins(version)
    require(files == load(directory / "inputs.json"), "Recorded input drift")
    for name, digest in files.items():
        require(sha(root / name) == digest, "Local input drift: " + name)
    served = {k.replace(".glb", "-astra_fit.glb"): v for k, v in files.items()
              if k == "studio.js" or k.endswith(".glb")}
    require(load(directory / "served.json") == served, "Missing or changed served routes")
    state = load(directory / "state.json")
    require(not (directory / "error.txt").exists(), "Worker error: " + str(directory / "error.txt"))
    count = state["count"]
    require(0 <= count <= TOTAL, "Invalid receipt count")
    # A running writer can append rows before the watchdog publishes its next snapshot.
    complete = (directory / "finished").exists() and (directory / "review.json").exists()
    lines = (directory / "rows.jsonl").read_bytes().split(b"\n") if count else [b""]
    if complete and count == TOTAL:
        require(len(lines) == TOTAL + 1 and not lines[-1], "Final ledger size")
    require(len(lines) > count, "Truncated ledger")
    issues = Counter()
    flagged = {}
    for raw, identity in zip(lines[:count], expected(directory, count), strict=True):
        row = json.loads(raw)
        flags = validate(row, identity, version)
        if flags:
            issues.update(flags)
            flagged[row["key"]] = [row["clip"], sorted(flags), row["tail"]]
        if frames:
            for n in range(18):
                path = directory / f"{row['key']}-{n}.jpg"
                require(path.stat().st_size > 0, str(path))
    result = dict(version=version, published=count, total=TOTAL, time=state["time"],
                  complete=complete and count == TOTAL, frame_files_checked=18 * count if frames else 0,
                  issues=dict(issues), flagged=flagged)
    if result["complete"]:
        warnings = load(directory / "review.json")
        result["watchdog_rows"] = len(warnings)
        result["watchdog_only"] = sorted({r["key"] for r in warnings} - flagged.keys())
        result["audit_only"] = sorted(flagged.keys() - {r["key"] for r in warnings})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", type=int, choices=SCRIPTS)
    parser.add_argument("--frames", action="store_true", help="Check presence and size, not image quality")
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    report = snapshot(args.version, args.frames)
    print(json.dumps(report, indent=2))
    if args.require_complete and not report["complete"]:
        raise SystemExit("Sampling incomplete")

