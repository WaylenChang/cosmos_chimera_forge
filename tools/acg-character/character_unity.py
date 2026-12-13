"""Create a new, self-contained Unity Assets tree without launching Unity."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import sys

from character_fbx import paths
from character_profile import ID, ROOT, parse, write_new

FBX_MAGIC = b"Kaydara FBX Binary  \x00\x1a\x00"
RIGS = ("Generic", "Humanoid")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def model_path(root, identity):
    if not ID.fullmatch(identity):
        raise ValueError("expected a chr_ character ID")
    return root / "Assets/_Project/Art/Characters" / identity / "ACG" / (identity + "_acg.fbx")


def inventory(model, clips, readback):
    files = paths(model, clips)
    if set(readback["takes"]) != set(files):
        raise ValueError("animation readback differs from requested clips")
    if not all(readback.get(k) for k in ("bones", "meshes", "skinned")) or readback.get("model_actions"):
        raise ValueError("expected a skinned bind model without takes")
    entries = []
    for name, path in [(None, model), *files.items()]:
        with path.open("rb") as stream:
            if stream.read(len(FBX_MAGIC)) != FBX_MAGIC:
                raise ValueError(f"invalid binary FBX header: {path}")
        entries.append(dict(name=name, file=path.name, bytes=path.stat().st_size, sha256=sha(path)))
    return entries


def package(source, identity, clips, rig, blender, out):
    if not source.is_file() or source.suffix.lower() not in (".blend", ".glb"):
        raise ValueError("expected a .glb or .blend source")
    if rig not in RIGS:
        raise ValueError("unknown Unity rig")
    model = model_path(out, identity)
    paths(model, clips)
    out.mkdir(parents=True, exist_ok=False)
    digest = sha(source)
    request = out / "clips.json"
    write_new(request, clips)
    command = [str(blender), "-b", "--factory-startup", "--disable-autoexec", "-t", "2",
               "--python-exit-code", "1", "-P", str(ROOT / "character_fbx.py"), "--",
               "--source", str(source), "--out", str(model), "--clips-json", str(request)]
    with (out / "export.log").open("xb") as log:
        result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
    if result.returncode:
        raise ValueError(f"Blender export failed, see {out / 'export.log'}")
    if sha(source) != digest:
        raise ValueError("source changed during export")
    receipt = model.with_suffix(".fbx.json")
    details = parse(receipt.read_bytes())
    files = inventory(model, clips, details["readback"])
    if set(details["clips"]) != set(clips):
        raise ValueError("FBX clip set mismatch")
    receipt.rename(out / "blender-readback.json")
    data = dict(version=1, id=identity, rig=rig, model=model.name, clips=files[1:],
                model_sha256=files[0]["sha256"], unity_verified=False)
    write_new(model.with_suffix(".unity.json"), data)
    report = dict(version=1, id=identity, source=source.name, source_sha256=digest,
                  directory=model.parent.relative_to(out).as_posix(), assets=files,
                  readback_sha256=sha(out / "blender-readback.json"),
                  animation_scope="bone transforms", unity_verified=False, art_approved=False)
    write_new(out / "receipt.json", report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--id", required=True)
    parser.add_argument("--rig", choices=RIGS, default="Generic")
    parser.add_argument("--blender", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--clip", action="append", default=[])
    parser.add_argument("--clips-json", type=Path)
    args = parser.parse_args(argv)
    if args.clips_json:
        import json
        extra = json.loads(args.clips_json.read_bytes())
        if not isinstance(extra, list):
            parser.error("expected a JSON array of animation names")
        args.clip.extend(extra)
    try:
        report = package(args.source, args.id, args.clip, args.rig, args.blender, args.out)
    except (OSError, ValueError, KeyError) as exc:
        parser.error(str(exc))
    print(args.out / report["directory"])


if __name__ == "__main__":
    main()
