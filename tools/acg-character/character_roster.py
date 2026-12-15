"""Generate per-character check profiles from a minimal index or a mounted characters directory."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

from character_profile import ID, SPECS, digest, encode, parse, resolve, write_new


FEATURES = "_designed_prompts/_character_feature_lookup_table.json"
INDEX = SPECS / "roster.json"
MODEL_EXT = {".glb", ".gltf", ".blend", ".fbx", ".vrm"}


def _identity(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError(f"invalid full character ID: {value!r}")
    return value


def _rows(items, field):
    if not isinstance(items, list):
        raise ValueError("expected a character array")
    result = {}
    for row in items:
        if not isinstance(row, dict):
            raise ValueError("expected a character object")
        key = _identity(row.get(field))
        if key in result:
            raise ValueError(f"duplicate character: {key}")
        result[key] = row
    return result


def snapshot(characters):
    """Keep identities only. The second hash binds the sorted full directory ID list."""
    raw = (characters / FEATURES).read_bytes()
    ids = _rows(parse(raw).get("characters"), "id")
    if not ids:
        raise ValueError("empty feature table")
    folders = sorted(_identity(p.name) for p in characters.glob("chr_*") if p.is_dir())
    if not folders:
        raise ValueError("no character directories found; check the mounted root")
    return {
        "version": 1,
        "sha256": {"feature_table": digest(raw), "directory_ids": digest(encode(folders))},
        "characters": [
            {"id": key, "source": "feature_table" if key in ids else "directory"}
            for key in sorted(ids.keys() | set(folders))
        ],
    }


def _load_index(index):
    if type(index.get("version")) is not int or index["version"] != 1:
        raise ValueError("unsupported character index version")
    hashes = index.get("sha256")
    if not isinstance(hashes, dict) or set(hashes) != {"feature_table", "directory_ids"} or any(
            not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value)
            for value in hashes.values()):
        raise ValueError("missing or invalid source SHA-256")
    rows = _rows(index.get("characters"), "id")
    if not rows or any(r.get("source") not in ("feature_table", "directory") for r in rows.values()):
        raise ValueError("empty character index or invalid source")
    return rows


def _assets(root, key):
    result = {"status": "unknown", "files": [], "prompts": [], "archives": []}
    if root is None:
        return result
    folder = root / key
    if not folder.is_dir():
        result["status"] = "directory_missing"
        return result
    result["prompts"] = sorted(p.relative_to(root).as_posix() for p in folder.glob("*.prompt.md*")
                               if p.is_file())
    # A zipped handoff or reference image does not demonstrate a usable model.
    archives = {".zip", ".7z", ".rar", ".tar", ".tgz", ".gz"}
    for path in folder.rglob("*"):
        suffix = path.suffix.lower()
        if suffix not in MODEL_EXT and suffix not in archives:
            continue
        if path.is_file() and path.stat().st_size > 0:
            field = "files" if suffix in MODEL_EXT else "archives"
            result[field].append(path.relative_to(root).as_posix())
    result["files"].sort()
    result["archives"].sort()
    if result["files"]:
        result["status"] = "model_files"
    elif result["archives"]:
        result["status"] = "archives_only"
    else:
        result["status"] = "unmodeled"
    receipt = folder / "目前採用版本.json"
    if receipt.is_file():
        record = parse(receipt.read_bytes())
        if record.get("character") != key:
            raise ValueError(f"adoption record ID mismatch for {key}")
        result["adoption_record"] = receipt.relative_to(root).as_posix()
    return result


def _overlay(base, changes):
    result = dict(base)
    for key, value in changes.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            result[key] = _overlay(base[key], value)
        else:
            result[key] = value
    return result


def build_roster(characters=None, *, specs=SPECS, overrides=None, index=None):
    """Return (manifest, ID -> v1 profile). Missing presets are valid only for checking."""
    if characters is not None and index is not None:
        raise ValueError("choose either a live source or an offline index")
    source = snapshot(characters) if characters is not None else parse(
        (index if index is not None else specs / "roster.json").read_bytes())
    rows = _load_index(source)
    overrides = {} if overrides is None else overrides
    if not isinstance(overrides, dict) or overrides.keys() - rows.keys():
        raise ValueError("overrides must be keyed by known full character IDs")
    templates = {}
    for path in sorted((specs / "profiles").glob("*.json")):
        template = parse(path.read_bytes())
        key = _identity(template.get("id"))
        if key in templates:
            raise ValueError(f"duplicate profile: {key}")
        templates[key] = path.relative_to(specs).as_posix(), template
    profiles, entries = {}, []
    for key, row in sorted(rows.items()):
        path, base = templates.get(key, (None, {"version": 1, "id": key, "build": {},
                                                "rig": {}, "face": {}, "wardrobe": {},
                                                "variant": {}, "outfit_defaults": {}}))
        changes = overrides.get(key, {})
        if not isinstance(changes, dict) or {"id", "version"} & changes.keys():
            raise ValueError(f"{key}: cannot override profile identity or version")
        profile = _overlay(base, changes)
        face = profile.get("face")
        if isinstance(face, dict) and "mode" in face:
            if face["mode"] == "簡化":
                profile["face"] = {**face, "mode": "simplified"}
            elif face["mode"] not in ("standard", "simplified"):
                raise ValueError(f"{key}: invalid face.mode")
        spec, plan = resolve(profile, specs, require_preset=False)
        profiles[key] = profile
        entries.append({"id": key, "source": row["source"], "assets": _assets(characters, key),
                        "profile": f"profiles/{key}.json", "template": path,
                        "profile_sha256": digest(encode(profile)),
                        "preset_sha256": plan["preset_sha256"], "build_sha256": plan["build_sha256"],
                        "mode": "starter" if spec is None else "preset",
                        "preset": profile.get("preset"), "overridden": bool(changes)})
    return {
        "version": 1, "schema": "BOTW-1", "asset_scan": "live" if characters is not None else "offline",
        "source_sha256": source["sha256"], "feature_table": FEATURES,
        "counts": {"total": len(entries), "modes": dict(Counter(x["mode"] for x in entries)),
                   "assets": dict(Counter(x["assets"]["status"] for x in entries))},
        "characters": entries,
    }, profiles


def export_roster(characters, out, *, specs=SPECS, overrides=None, index=None, index_out=None):
    """Write profiles first, publishing the manifest only after all profile writes succeed."""
    if index_out is not None and characters is None:
        raise ValueError("--index-out requires --characters")
    if index_out is not None and index_out.exists():
        raise FileExistsError(index_out)
    roster, profiles = build_roster(characters, specs=specs, overrides=overrides, index=index)
    out.mkdir(parents=True, exist_ok=False)
    for row in roster["characters"]:
        write_new(out / row["profile"], profiles[row["id"]])
    if index_out is not None:
        write_new(index_out, {"version": 1, "sha256": roster["source_sha256"],
                              "characters": [{k: r[k] for k in ("id", "source")}
                                             for r in roster["characters"]]})
    write_new(out / "roster.json", roster)
    return roster


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--characters", type=Path, help="mounted Drive characters folder")
    source.add_argument("--index", type=Path, help="offline index (default specs/roster.json)")
    parser.add_argument("--out", type=Path, required=True, help="new directory")
    parser.add_argument("--index-out", type=Path, help="new minimal index from --characters")
    parser.add_argument("--overrides", type=Path, help="JSON mapping full IDs to profile changes")
    args = parser.parse_args(argv)
    changes = parse(args.overrides.read_bytes()) if args.overrides else None
    result = export_roster(args.characters, args.out, overrides=changes, index=args.index,
                           index_out=args.index_out)
    print(args.out / "roster.json", result["counts"])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(f"character roster: {exc}")
