"""Read-only verification of Review28 evidence or a fresh diagnostic replay."""
import argparse
import hashlib
import math
from pathlib import Path

from check_astra22 import ROOT, ROLES, load, require, sha
from check_astra25 import SNAPSHOT as CONTROL
from install_astra28 import extend, overlay, studio

BASE = ROOT / "Art/_incoming/astraArt18/fitting"
SNAPSHOT = ROOT / "docs/pipeline/characters/astra28-evidence.json"
RAIN = "amemori_sumiha"
FRAMES = {"idle": 61, "walk": 33, "run": 23, "getup": 31, "trap_place": 39}
GUIDES = {
    "roen": {"pass", "LeftTape", "RightTape", "Webbing", "Webbing.001", "Tie", "Tie.001"},
    RAIN: {side + str(i) for side in ("Left", "Right") for i in range(3)},
    "yeh_chengxi": set(),
}
HEAD = ("front", "quarter", "side", "back", "top", "high", "hat")
LOW = ("low", "lowAlt", "lowBack", "lowRun")


def metric(value, label):
    require(type(value) in (float, int) and math.isfinite(value) and value >= 0, label)
    return value


def motion(role, rows):
    expected = [(style, clip) for style in ("original", "alternate") for clip in FRAMES]
    require([(r["style"], r["clip"]) for r in rows] == expected, f"{role}: pose ledger")
    for row in rows:
        clip = row["clip"]
        label = f"{role}/{row['style']}/{clip}"
        require(row["frames"] == FRAMES[clip], label + " frame count")
        require(row["faces"] == (36981 if role == RAIN else 0), label + " lining faces")
        for field, limit in (("error", .01), ("renderError", .01), ("cuff", .01),
                             ("drift", 1e-6), ("reset", 0)):
            require(metric(row[field], label + field) <= limit, label + " " + field)
        require(set(row["bend"]) == GUIDES[role], label + " missing or unexpected guides")
        for group in ("peak", "bend", "travel"):
            for key, value in row[group].items():
                metric(value, f"{label} {group}/{key}")
        if clip == "run":
            require(row["travel"]["hair"] > 0, label + " no hair response")
            require(all(x > 0 for x in row["bend"].values()), label + " rigid guide")
    return sum(r["frames"] for r in rows)


def shots(role, before, after):
    tags = HEAD + (LOW if role == RAIN else ())
    require(before == after, role + " unmatched shot metadata")
    require(tuple(r["tag"] for r in after) == tags, role + " shot order")
    for row in after:
        tag = row["tag"]
        outfit = dict(row["outfit"])
        require(outfit["pack"] == "off" and outfit["bottoms"] ==
                ("alternate" if tag == "lowAlt" else "original"), tag + " outfit")
        if tag in HEAD:
            require(outfit["hat"] == ("original" if tag == "hat" and role != "roen" else "off"), tag + " headgear")
        require((row["clip"], row["clock"]) ==
                (("run", .25) if tag == "lowRun" else ("idle", .3)), tag + " clock")
        require(row["visible"] and row["body"] > 0 and
                math.isclose(math.hypot(*row["dir"]), 1, abs_tol=1e-6), tag + " view")


def digest(folder, names):
    h = hashlib.sha256()
    for name in sorted(names):
        h.update(f"{name} {sha(folder / name)}\n".encode())
    return h.hexdigest()


def evidence(folder):
    run = folder / "review28"
    for role in ROLES:
        shots(role, load(run / "before" / (role + "-shots.json")), load(run / (role + "-shots.json")))
    refs = [f"{r}/refs/chr_protagonist_{r}_01_portrait_{angle}.png"
            for r in ROLES for angle in ("front", "3quarter", "side", "back")]
    images = [prefix + r + "-" + tag + ".jpg" for prefix in ("", "before/") for r in ROLES
              for tag in HEAD + (LOW if r == RAIN else ())]
    records = [prefix + r + "-shots.json" for r in ROLES for prefix in ("", "before/")]
    records += [r + "-motion28.json" for r in ROLES]
    return {"sheets": digest(folder.parent, refs), "paired_images": digest(run, images),
            "ledgers": digest(run, records), "report": sha(run / "review.html")}


def audit(folder=BASE, replay=None):
    control = load(CONTROL)["files"]
    models = {role + ".glb": control["review25/" + role + ".glb"] for role in ROLES}
    if replay is None:
        source = folder / "review26/before/studio.js"
        require(sha(source) == control["review25/studio.js"], "Review25 script drift")
        result = source.read_text(encoding="utf8")
        for n, make in enumerate((studio, extend, overlay), 26):
            run = folder / f"review{n}"
            result = make(result)
            require(result == (run / "studio.js").read_text(encoding="utf8"), f"Review{n} reconstruction")
            files = {name: sha(run / name) for name in (*models, "studio.js")}
            require(files == load(run / "served.json"), f"Review{n} recorded server hashes")
            require(all(files[k] == v for k, v in models.items()), f"Review{n} model drift")
        require(evidence(folder) == load(SNAPSHOT), "Review28 evidence drift")
        print("Review26-28 scripts, model inputs, 12 sheets and 25 paired views match.")
    else:
        run = replay
        require(all(sha(run / k) == v for k, v in models.items()), "Replay model drift")
        require(sha(run / "studio25.js") == control["review25/studio.js"], "Baseline drift")
        source = (run / "studio25.js").read_text(encoding="utf8")
        require(overlay(extend(studio(source))) == (run / "studio.js").read_text(encoding="utf8"),
                "Replay overlay drift")
        for role in ROLES:
            before = load(folder / "review28/before" / (role + "-shots.json"))
            shots(role, before, load(run / (role + "-shots.json")))
            for shot in before:
                path = run / f"{role}-{shot['tag']}.jpg"
                require(path.read_bytes().startswith(b"\xff\xd8"), f"Missing JPEG: {path}")
    for role in ROLES:
        count = motion(role, load(run / (role + "-motion28.json")))
        print(f"{role}: {count} diagnostic samples")
    print("Offline records only. Check the live mount, rendered surfaces and remaining acceptance separately.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, help="Check a fresh stage against the archived camera controls")
    args = parser.parse_args()
    try:
        audit(replay=args.replay)
    except (OSError, KeyError, TypeError, ValueError, IndexError) as exc:
        parser.error(str(exc))

