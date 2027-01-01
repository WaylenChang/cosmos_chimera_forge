"""Resolve an explicit Amemori study and verify its local inputs without starting a room."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "docs/pipeline/characters/amemori-studies.csv"
MODEL = "amemori_sumiha.glb"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_index(path=INDEX):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["revision"]
            require(re.fullmatch(r"C[0-9]*", key) and key not in rows, f"Invalid revision {key}")
            require(row["parent"] in rows if rows else row["parent"] == "-", f"Invalid parent of {key}")
            for field in ("folder", "slot", "focus"):
                require(re.fullmatch(r"[A-Za-z0-9_-]+", row[field]), f"{key} {field}")
            for field in ("glb_sha256", "manifest_sha256"):
                if field != "manifest_sha256" or row["parent"] != "-":
                    require(re.fullmatch(r"[0-9a-f]{64}", row[field]), f"{key} {field}")
            rows[key] = row
    require(rows, "Empty index")
    require(len({(r["folder"], r["slot"]) for r in rows.values()}) == len(rows), "Duplicate location")
    return rows


def history(rows, key):
    require(key in rows, f"Unindexed revision {key}")
    chain = []
    while key != "-":
        chain.append(key)
        key = rows[key]["parent"]
    return chain[::-1]


def verify(rows, key, local):
    row = rows[key]
    study = (local / row["folder"]).resolve()
    slot = (study / row["slot"]).resolve()
    require(study.parent == local.resolve() and slot.parent == study, f"External study {key}")
    require(digest(slot / MODEL) == row["glb_sha256"], f"{key} GLB mismatch")
    if row["parent"] == "-":
        return "Root GLB only"
    parent = rows[row["parent"]]
    require(digest(study / "base" / MODEL) == parent["glb_sha256"], f"{key} wrong base")
    manifest = slot / "SHA256SUMS.txt"
    require(digest(manifest) == row["manifest_sha256"], f"{key} changed manifest")
    seen = set()
    for line in manifest.read_text(encoding="utf-8-sig").splitlines():
        expected, name = line.split("  ", 1)
        item = (slot / name).resolve()
        require(item.is_relative_to(slot) and item not in seen, f"{key} invalid path {name}")
        require(digest(item) == expected, f"{key} mismatched {name}")
        seen.add(item)
    require({slot / MODEL, slot / "motion.json"} <= seen and any(p.suffix == ".blend" for p in seen),
            f"{key} incomplete manifest")
    motion = json.loads((slot / "motion.json").read_bytes())
    require(motion["roles"]["amemori_sumiha"]["sha256"] == row["glb_sha256"], f"{key} motion binding")
    return f"{len(seen)} sealed files + base"


ALIASES = {
    "hair-bow": {"bow", "bow-tail", "bow-tails", "hair-ribbon", "ribbon", "ribbon-tails", "lower-ribbon"},
    "temple-flower": {"flower", "flower-pin"},
    "barrette": {"hairpin", "hair-clip"},
    "wrap-top": {"top", "kosode", "jacket", "lapel"},
    "skirts": {"skirt", "pleats", "pleated-skirt"},
    "sleeves": {"furisode", "sleeve", "sleeve-hem", "left-sleeve", "right-sleeve"},
    "apron": {"front-panel", "front-apron"},
    "obi-knot-tassels": {"belt", "sash", "obi", "knot", "waist-knot", "waist-tassels"},
    "pennant-slip": {"hip-pennant", "prayer-slip", "pennant", "waist-ribbon"},
    "harness": {"shoulder-straps", "chest-harness"},
    "thigh-pouch": {"leg-bag", "thigh-bag"},
    "boots": {"boot", "shoes", "footwear"},
    "socks": {"sock", "knee-socks", "stockings"},
    "pack-pendants": {"pack", "backpack", "pendants", "side-pendants"},
    "gloves-watch": {"hands", "gloves", "glove", "watch", "wristwatch", "wristbands"},
}


def reviewed(rows, focus):
    slug = re.sub(r"[ _-]+", "-", focus.casefold().strip())
    return [key for key, row in rows.items()
            if slug == row["focus"] or slug in ALIASES.get(row["focus"], ())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", type=str.upper, help="Named base, for example C135")
    parser.add_argument("--verify", choices=["base", "all"], help="Check local bytes, including parent copy")
    parser.add_argument("--next", dest="focus", help="Screen a subject across all branches. Exit 1 for reviewed, 2 for unknown")
    args = parser.parse_args()
    try:
        rows = load_index()
        key = args.revision
        chain = history(rows, key)
        current = rows[key]
        print("Ancestry:", " -> ".join(chain))
        print("Source:", ROOT / ".local" / current["folder"] / current["slot"])
        print("GLB:", current["glb_sha256"], "recorded port:", current["port"])
        print("Also reviewed outside this chain:",
              ", ".join(f"{k} {v['focus']}" for k, v in rows.items() if k not in chain) or "none")
        if args.verify:
            for target in rows if args.verify == "all" else [key]:
                print(target, verify(rows, target, ROOT / ".local"))
        if args.focus is not None:
            prior = reviewed(rows, args.focus)
            if prior:
                print("Already reviewed:", ", ".join(prior), "Revisit only with explicit scope.")
                raise SystemExit(1)
            parser.error("Uncatalogued subject. Inspect owner and sheets before labeling it untouched.")
        print("Offline only. Verify the mounted player and model separately.")
    except (KeyError, OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
