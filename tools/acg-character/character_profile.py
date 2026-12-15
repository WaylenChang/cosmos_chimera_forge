"""Expand a character preset and audit the resulting delivery separately from artistic approval."""
import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import sys

ROOT = Path(__file__).resolve().parent
SPECS = ROOT / "specs"
ID = re.compile(r"chr_[a-z0-9]+(?:_[a-z0-9]+)*")
SECTIONS = ("rig", "face", "wardrobe")
SIGNATURES = {"rig": ("bones", "clips", "covered_clips"), "face": ("signature",),
              "wardrobe": ("lod_signature",)}


def unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key: {key}")
        obj[key] = value
    return obj


def parse(raw):
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")
    json.dumps(obj, allow_nan=False)
    return obj


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def merge(base, changes, path="build"):
    """Replace lists as units. Accidental misspellings must not create unused controls."""
    out = deepcopy(base)
    for key, value in changes.items():
        name = f"{path}.{key}"
        if key not in base:
            if path != "build.targets" or type(value) not in (int, float):
                raise ValueError(f"unknown setting {name}")
            out[key] = value
            continue
        old = base[key]
        if isinstance(old, dict) and isinstance(value, dict):
            out[key] = merge(old, value, name)
        elif type(old) in (int, float) and type(value) in (int, float):
            out[key] = value
        elif isinstance(old, list) and isinstance(value, list):
            if old and not all(isinstance(v, type(old[0])) for v in value):
                raise ValueError(f"invalid item in {name}")
            out[key] = deepcopy(value)
        elif type(old) is type(value) and not isinstance(value, dict):
            out[key] = value
        else:
            raise ValueError(f"invalid type for {name}")
    return out


def resolve(profile, specs=SPECS, *, require_preset=True):
    allowed = {"version", "id", "preset", "build", "variant", "outfit_defaults", *SECTIONS}
    if set(profile) - allowed or profile.get("version") != 1 or type(profile["version"]) is not int:
        raise ValueError("expected character profile version 1 without unknown keys")
    for key in (("id", "preset") if require_preset or "preset" in profile else ("id",)):
        if not isinstance(profile.get(key), str) or not ID.fullmatch(profile[key]):
            raise ValueError(f"invalid {key}")
    for section in ("build", *SECTIONS):
        if not isinstance(profile.get(section, {}), dict):
            raise ValueError(f"{section} must be an object")
    fields = {
        "rig": {"aliases", "required_clips", "secondary_patterns", "required_secondary"},
        "face": {"mode", "nodes", "aliases", "hair"},
        "wardrobe": {"slots", "masks", "hair_slot"},
    }
    for section, keys in fields.items():
        unknown = profile.get(section, {}).keys() - keys
        if unknown:
            raise ValueError(f"unknown {section} settings: {sorted(unknown)}")
    outfit = profile.get("outfit_defaults", {})
    if not isinstance(outfit, dict) or any(not slot.strip() or style not in ("original", "alternate", "off")
                                           for slot, style in outfit.items()):
        raise ValueError("outfit_defaults requires slot names and original/alternate/off")
    variant = profile.get("variant", {})
    if not isinstance(variant, dict) or set(variant) - {"jaw_width"}:
        raise ValueError("expected variant.jaw_width")
    width = variant.get("jaw_width", 0)
    if type(width) not in (float, int) or not -0.05 <= width <= 0.05:
        raise ValueError("variant.jaw_width must be in [-0.05, 0.05]")
    changes = profile.get("build", {})
    if "id" in changes:
        raise ValueError("identity belongs in profile.id")
    if "preset" not in profile:
        if changes:
            raise ValueError("build overrides require a preset")
        return None, {"version": 1, "id": profile["id"], "profile": profile,
                      "preset_sha256": None, "build_sha256": None,
                      "schema": "BOTW-1", "art_approved": False}
    raw = (specs / (profile["preset"] + ".json")).read_bytes()
    base = parse(raw)
    if base.get("id") != profile["preset"]:
        raise ValueError("preset identity mismatch")
    spec = merge(base, changes)
    spec["id"] = profile["id"]
    height = spec.get("height_cm")
    if type(height) not in (float, int) or not math.isfinite(height) or height <= 0:
        raise ValueError("height_cm must be positive")
    for name, value in spec.get("proportions", {}).items():
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"invalid proportion {name}")
    plan = {"version": 1, "id": profile["id"], "profile": profile,
            "preset_sha256": digest(raw), "build_sha256": digest(encode(spec)),
            "schema": "BOTW-1", "art_approved": False}
    return spec, plan


def read_glb(path):
    with path.open("rb") as f:
        size = path.stat().st_size
        head = f.read(20)
        if len(head) != 20:
            raise ValueError(f"{path}: truncated header")
        magic, version, total, length, kind = struct.unpack("<4sIII4s", head)
        if (magic, version, total, kind) != (b"glTF", 2, size, b"JSON") or length % 4 or length > size - 20:
            raise ValueError(f"{path}: malformed GLB")
        raw = f.read(length)
        doc = parse(raw)
        if doc.get("asset", {}).get("version") != "2.0":
            raise ValueError(f"{path}: expected glTF 2.0")
        h = hashlib.sha256(head + raw)
        while block := f.read(1024 * 1024):
            h.update(block)
    return doc, h.hexdigest()


def compare(full, lod):
    differences = []
    for section, fields in SIGNATURES.items():
        for field in fields:
            left, right = (x[section]["facts"] for x in (full, lod))
            if field not in left or field not in right or left[field] != right[field]:
                differences.append(f"LOD1 mismatch: {section}.{field}")
    return differences


def check(plan, folder, source_id=None, *, single_glb=None):
    from character_face import audit_face
    from character_rig import audit_rig
    from character_motion_screen import screen
    from character_wardrobe import audit_wardrobe

    validators = {"rig": audit_rig, "face": audit_face, "wardrobe": audit_wardrobe}
    prefix = plan["id"] if source_id is None else source_id
    if not ID.fullmatch(prefix):
        raise ValueError("invalid source ID")
    assets, errors, warnings = {}, [], []
    if single_glb is None:
        paths = {"full": folder / (prefix + ".glb"), "lod": folder / (prefix + "_LOD1.glb")}
    else:
        paths = {"single": single_glb}
    for tag, path in paths.items():
        doc, sha = read_glb(path)
        asset = assets[tag] = {"file": path.name, "sha256": sha}
        for section, audit in validators.items():
            result = asset[section] = audit(doc, plan["profile"].get(section, {}))
            for key, output in (("errors", errors), ("warnings", warnings)):
                output.extend(f"{tag}/{section}: {s}" for s in result[key])
        if not asset["rig"]["errors"]:
            motion = screen(path, doc, set(asset["rig"]["facts"]["bones"].values()))
            asset["motion"] = motion
            if motion["review"] or motion["skipped_tracks"] or not motion["checked_tracks"]:
                warnings.append(f"{tag}: review rotation keys and coverage in motion")
        slots = asset["wardrobe"]["facts"].get("slots", {})
        for slot in plan["profile"].get("outfit_defaults", {}):
            if slot not in slots:
                errors.append(f"{tag}: unknown outfit slot {slot}")
    if single_glb is None and not errors:
        errors.extend(compare(assets["full"], assets["lod"]))
    return {**plan, "source_id": prefix, "assets": assets, "errors": errors, "warnings": warnings,
            "structure_ok": not errors, "pending": [
                "BLEND 重開與形變、來源和候選對照", "BOTW-1 人體動力與逐段原速美術",
                "捏臉極值、口型、眨眼及髮根", "混搭、碰撞、受力與次級動態", "目的端效能與切換"]}


def write_new(path, obj):
    data = encode(obj)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)


def trial(plan, folder, out, blender, source_id=None):
    """Create new trial files only. A receipt is written after both GLBs have been read back."""
    from character_outfit import generate
    import subprocess

    profile = plan["profile"]
    jaw = profile.get("variant", {}).get("jaw_width", 0)
    clothes = profile.get("outfit_defaults")
    if not (jaw or clothes):
        raise ValueError("trial requires a nonzero variant.jaw_width or outfit_defaults")
    if jaw and not blender:
        raise ValueError("pass --blender for native face trials")
    if profile.get("build"):
        raise ValueError("build overrides require prepare; trial only derives from a candidate")
    report = check(plan, folder, source_id)
    if report["errors"]:
        raise ValueError("source structure: " + "; ".join(report["errors"][:4]))
    source = folder / (report["source_id"] + ".blend")
    if jaw and not source.is_file():
        raise FileNotFoundError(source)
    out.mkdir(parents=True, exist_ok=False)
    write_new(out / "source.json", report)
    config = out / "profile.json"
    write_new(config, profile)
    receipt = {"id": plan["id"], "art_approved": False, "combined_export": False}
    transfer = out / "face-map.npz"
    if jaw:
        from character_face_transfer import generate as transfer_face
        target = out / "face" / (plan["id"] + ".blend")
        command = [str(blender), "-b", "--factory-startup", "--disable-autoexec", "-t", "2",
                   "--python-exit-code", "1", "-P", str(ROOT / "character_variant.py"), "--",
                   "--source", str(source), "--profile", str(config), "--out", str(target),
                   "--transfer", str(transfer)]
        with (out / "blender.log").open("xb") as log:
            result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            raise ValueError(f"Blender failed, see {out / 'blender.log'}")
        receipt["face"] = parse(target.with_suffix(".json").read_bytes())
        with target.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != receipt["face"]["output_sha256"]:
                raise ValueError("variant output digest mismatch")
    target = out / "models"
    target.mkdir()
    for tag, info in report["assets"].items():
        source_glb = folder / info["file"]
        dest = target / (plan["id"] + (".glb" if tag == "full" else "_LOD1.glb"))
        if jaw:
            receipt[tag] = transfer_face(source_glb, config, transfer, dest)
        else:
            receipt[tag] = generate(source_glb, config, dest)
        if jaw and receipt[tag]["face_transfer"]["source_sha256"] != receipt["face"]["source_sha256"]:
            raise ValueError("mismatched face source")
        with source_glb.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != info["sha256"]:
                raise ValueError(f"{source_glb.name}: source changed during generation")
    if receipt["full"]["defaults"] != receipt["lod"]["defaults"]:
        raise ValueError("effective outfit mismatch")
    review = check(plan, target)
    write_new(out / "review.json", review)
    if review["errors"]:
        raise ValueError("output structure: " + "; ".join(review["errors"][:4]))
    for tag in ("full", "lod"):
        before, after = (record["assets"][tag] for record in (report, review))
        if before["rig"]["facts"]["clips"] != after["rig"]["facts"]["clips"]:
            raise ValueError(f"{tag}: changed clip list")
    receipt["combined_export"] = bool(jaw and clothes)
    write_new(out / "receipt.json", receipt)
    print(out / "receipt.json")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    init = sub.add_parser("init")
    init.add_argument("preset")
    init.add_argument("id")
    init.add_argument("out", type=Path)
    init.add_argument("--like", type=Path, help="inherit requirements and overrides from a compatible profile")
    for cmd in ("prepare", "check", "trial"):
        p = sub.add_parser(cmd)
        p.add_argument("profile", type=Path)
        p.add_argument("--out", required=True, type=Path)
        if cmd == "check":
            p.add_argument("--baseline", type=Path, help="prior GLB pair for regression prioritization")
            p.add_argument("--timeline", action="store_true", help="compare fixed and active animation times")
        if cmd == "trial":
            p.add_argument("--blender", type=Path)
            p.add_argument("--source-id", help="explicit base character ID when deriving a new trial")
        if cmd == "check":
            inputs = p.add_mutually_exclusive_group(required=True)
            inputs.add_argument("--candidate", type=Path)
            inputs.add_argument("--single-glb", type=Path, help="inspect one GLB without comparing LODs")
        if cmd == "trial":
            p.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.cmd == "init":
        profile = {"version": 1, "id": args.id, "preset": args.preset,
                   "build": {}, "variant": {"jaw_width": 0}, "outfit_defaults": {},
                   "rig": {}, "face": {}, "wardrobe": {}}
        if args.like:
            template = parse(args.like.read_bytes())
            if template.get("preset") != args.preset:
                raise ValueError("template and preset must match")
            profile = {**template, "id": args.id}
        resolve(profile)
        write_new(args.out, profile)
        return 0
    spec, plan = resolve(parse(args.profile.read_bytes()), require_preset=args.cmd == "prepare")
    if args.cmd == "trial":
        trial(plan, args.candidate, args.out, args.blender, args.source_id)
        return 0
    if args.cmd == "prepare":
        args.out.mkdir(parents=True, exist_ok=False)
        write_new(args.out / "build.json", spec)
        write_new(args.out / "plan.json", plan)
        print(args.out / "build.json")
        return 0
    if args.single_glb and (args.baseline or args.timeline):
        parser.error("--baseline and --timeline require a paired --candidate")
    report = check(plan, args.candidate, single_glb=args.single_glb)
    if args.baseline:
        from character_review_scope import queue
        scope = queue(args.baseline, args.candidate, plan["id"])
        for tag, asset in report["assets"].items():
            if asset["sha256"] != scope["assets"][tag]["after"]:
                raise ValueError(f"{tag}: candidate changed during comparison")
        report["regression"] = scope
    if args.timeline:
        from character_timeline import audit_pair
        paths = [args.candidate / report["assets"][k]["file"] for k in ("full", "lod")]
        timeline = audit_pair(*paths)
        for tag, asset in report["assets"].items():
            if asset["sha256"] != timeline["facts"][tag]["sha256"]:
                raise ValueError(f"{tag}: candidate changed during timing audit")
        report["timeline"] = timeline["facts"]
        for field in ("errors", "warnings"):
            report[field].extend(f"timeline: {item}" for item in timeline[field])
        report["structure_ok"] = not report["errors"]
    write_new(args.out, report)
    print(f"{report['id']} | errors {len(report['errors'])} | warnings {len(report['warnings'])} | {args.out}")
    for message in report["errors"][:10]:
        print(message, file=sys.stderr)
    return int(bool(report["errors"]))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, TypeError, KeyError, IndexError, AttributeError) as error:
        sys.exit(f"character profile: {error}")
