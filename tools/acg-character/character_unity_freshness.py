"""Read-only provenance check for character_unity v1 packages. No Blender or Unity run."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

from character_fbx import paths
from character_profile import ID, parse
from character_unity import FBX_MAGIC, RIGS, model_path, sha


def require(condition, message):
    if not condition:
        raise ValueError(message)


def animations(path):
    with path.open("rb") as stream:
        header = stream.read(20)
        require(len(header) == 20, f"truncated GLB: {path}")
        magic, version, size, count, kind = struct.unpack("<4sIII4s", header)
        require((magic, version, size, kind) == (b"glTF", 2, path.stat().st_size, b"JSON")
                and 0 < count <= size - 20 and not count % 4, f"bad GLB header: {path}")
        data = json.loads(stream.read(count))
    require(isinstance(data["animations"], list), "expected GLB animation list")
    names = [a["name"] for a in data["animations"]]
    require(names and all(isinstance(n, str) and n for n in names)
            and len(set(names)) == len(names), f"invalid animation names: {path}")
    return set(names)


def model_hashes(models, identity, blend, pins, facts):
    files = [models / (identity + suffix) for suffix in (".blend", ".glb", "_LOD1.glb")]
    if blend:
        require(blend.name == files[0].name, "unexpected BLEND filename")
        files[0] = blend
    current = {f.name: sha(f) for f in files}
    facts["models"] = current
    require(set(pins) == set(current), "expected trusted SHA-256 for all three models")
    changed = [name for name, digest in current.items() if pins[name] != digest]
    require(not changed, f"model evidence mismatch: {changed}")
    clips = animations(files[1])
    require(clips == animations(files[2]), "GLB/LOD1 animation sets differ")
    facts["model_clips"] = len(clips)
    return {f.name: f for f in files}, clips


def local(package, path):
    require(path.resolve().is_relative_to(package.resolve()), f"path escapes package: {path}")
    return path


def inventory(package, identity, receipt, facts):
    model = model_path(package, identity)
    folder = model.parent
    require(type(receipt["version"]) is int and receipt["version"] == 1 and receipt["id"] == identity
            and receipt["directory"] == folder.relative_to(package).as_posix(), "receipt identity or directory")
    requested = json.loads(local(package, package / "clips.json").read_bytes().decode("utf-8-sig"))
    expected = {None: model, **paths(model, requested)}
    entries = receipt["assets"]
    require(isinstance(entries, list) and len(entries) == len(expected)
            and {e["name"] for e in entries} == set(expected), "receipt assets differ from clips.json")
    manifest = parse(local(package, model.with_suffix(".unity.json")).read_bytes())
    require(type(manifest["version"]) is int and manifest["version"] == 1 and manifest["id"] == identity
            and manifest["model"] == model.name and manifest["rig"] in RIGS, "manifest identity, rig or model")
    require({f.name for f in folder.iterdir() if f.suffix.lower() == ".fbx"}
            == {f.name for f in expected.values()}, "missing or extra FBX in ACG")
    clips = manifest["clips"]
    require(isinstance(clips, list) and len(clips) == len(requested)
            and {e["name"] for e in clips} == set(requested), "manifest clips differ")
    index = {e["name"]: e for e in clips}
    for entry in entries:
        name = entry["name"]
        path = local(package, expected[name])
        require(path.name == entry["file"] and path.stat().st_size == entry["bytes"],
                f"receipt name or size mismatch: {path.name}")
        with path.open("rb") as stream:
            require(stream.read(len(FBX_MAGIC)) == FBX_MAGIC, f"invalid FBX header: {path.name}")
        require(sha(path) == entry["sha256"], f"FBX digest mismatch: {path.name}")
        if name is None:
            require(manifest["model_sha256"] == entry["sha256"], "manifest model digest")
        else:
            require(all(index[name][k] == entry[k] for k in ("file", "bytes", "sha256")),
                    f"manifest mismatch: {name}")
    facts.update(fbx=len(entries), clips=len(requested), rig=manifest["rig"], fbx_integrity=True)
    return model, set(requested)


def valid_range(pair):
    return (isinstance(pair, list) and len(pair) == 2
            and all(type(x) in (int, float) and math.isfinite(x) for x in pair) and pair[1] > pair[0])


def check_readback(package, model, source_name, requested, facts):
    data = local(package, package / "blender-readback.json").read_bytes()
    facts["readback_sha256"] = hashlib.sha256(data).hexdigest()
    doc = parse(data)
    require(Path(doc["source"]).name == source_name, "readback source filename")
    require(Path(doc["model"]) == model.resolve(), "readback model path")
    rb = doc["readback"]
    require(all(type(rb[k]) is int and rb[k] > 0 for k in ("bones", "meshes", "skinned", "weighted_vertices"))
            and rb["model_actions"] == 0 and rb["model_fbx"]["animation_stacks"] == [], "invalid bind readback")
    require(isinstance(doc["clips"], dict) and isinstance(rb["takes"], dict)
            and set(doc["clips"]) == set(rb["takes"]) == requested, "readback clip set")
    for name in requested:
        take, frames = rb["takes"][name]
        clip = doc["clips"][name]
        require(isinstance(take, str) and take.endswith("|" + name), f"wrong take: {name}")
        require(valid_range(frames) and valid_range(clip["frames"]) and frames == clip["frames"]
                and type(clip["fps"]) in (int, float) and clip["fps"] > 0, f"take timing: {name}")
    facts.update(readback_consistent=True, recorded_source=doc["source"], bones=rb["bones"])
    return Path(doc["source"])


def check_timeline(timeline, readback, source_digest, facts):
    full = timeline["timeline"]["full"]
    require(full["sha256"] == source_digest, "timeline source mismatch")
    require(not timeline["errors"], "timeline report contains errors")
    held = []
    for name, clip in readback["clips"].items():
        row = full["clips"][name]
        require(clip["fps"] == full["fps"], f"fps mismatch: {name}")
        start, end = math.floor(row["start_frame"]), math.ceil(row["end_frame"])
        # character_fbx extends a single static pose by one frame for FBX.
        if start == end:
            end += 1
            held.append(name)
        require(clip["frames"] == [start, end], f"GLB to FBX range mismatch: {name}")
    facts.update(timing_checked=len(readback["clips"]), extended_static=sorted(held))


def audit(package, identity, models, pins, *, blend=None, exclude=(), readback_sha256=None,
          timeline=None):
    facts = dict(id=identity, fbx_integrity=False, readback_consistent=False,
                 source_current=False, unity_verified=False, art_approved=False)
    errors = []
    try:
        require(isinstance(identity, str) and ID.fullmatch(identity), "invalid character id")
        files, clips = model_hashes(models, identity, blend, pins, facts)
        receipt = parse(local(package, package / "receipt.json").read_bytes())
        source = receipt["source"]
        require(source in files, "source is not one of the current models")
        facts.update(source=source, receipt_sha256=receipt["source_sha256"])
        facts["source_current"] = facts["models"][source] == receipt["source_sha256"]
        if not facts["source_current"]:
            errors.append("stale FBX source SHA-256")
        model, requested = inventory(package, identity, receipt, facts)
        recorded = check_readback(package, model, source, requested, facts)
        expected = [readback_sha256] if readback_sha256 is not None else []
        if "readback_sha256" in receipt:
            expected.append(receipt["readback_sha256"])
        facts["readback_pinned"] = bool(expected) and all(
            value == facts["readback_sha256"] for value in expected)
        if expected and not facts["readback_pinned"]:
            errors.append("readback SHA-256 mismatch")
        if timeline is not None:
            require(source == identity + ".glb", "timeline requires full GLB export source")
            data = local(package, package / "blender-readback.json").read_bytes()
            require(hashlib.sha256(data).hexdigest() == facts["readback_sha256"], "readback changed")
            check_timeline(parse(timeline.read_bytes()), parse(data), facts["models"][source], facts)
        if recorded != files[source].resolve():
            errors.append("readback source path differs from current model")
        require(set(exclude) <= clips, "unknown exclusion")
        scope = clips - set(exclude)
        facts.update(excluded=sorted(exclude), missing=sorted(scope - requested), extra=sorted(requested - scope))
        if not scope or scope != requested:
            errors.append("FBX clips differ from selected model scope")
    except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
        errors.append(f"invalid or missing evidence: {exc}")
    return dict(ok=not errors, errors=errors, facts=facts)


def references(identity, pins, evidence):
    if pins:
        doc = parse(pins.read_bytes())
        for section, key in (("formats", "sha256"), ("files", "after")):
            if section in doc:
                entries = doc[section]
                require(isinstance(entries, dict) and all(isinstance(v, dict) and key in v
                                                          for v in entries.values()), "invalid model receipt")
                return {name: item[key] for name, item in entries.items()}
        return doc
    out = {}
    for suffix, path in zip((".blend", ".glb", "_LOD1.glb"), evidence, strict=True):
        doc = parse(path.read_bytes())
        require(("sha" in doc) != ("output" in doc), f"expected one sha or output: {path}")
        out[identity + suffix] = doc.get("sha", doc.get("output"))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--timeline", type=Path, help="character_profile check --timeline JSON for full GLB")
    parser.add_argument("--models", type=Path, required=True)
    parser.add_argument("--blend", type=Path, help="override BLEND location for split deliveries")
    parser.add_argument("--readback-sha256", help="independent digest of blender-readback.json")
    parser.add_argument("--exclude", action="append", default=[], help="explicit non-exported animation")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--pins", type=Path, help="trusted JSON filename to SHA-256 map")
    group.add_argument("--evidence", type=Path, nargs=3, metavar=("BLEND", "FULL", "LOD1"),
                       help="three trusted JSON records with sha or output")
    args = parser.parse_args(argv)
    try:
        pins = references(args.id, args.pins, args.evidence)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    result = audit(args.package, args.id, args.models, pins, blend=args.blend,
                   exclude=args.exclude, readback_sha256=args.readback_sha256, timeline=args.timeline)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
