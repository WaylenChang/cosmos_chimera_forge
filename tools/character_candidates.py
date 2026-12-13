"""List and archive named character GLBs for the shared review viewer."""

from __future__ import annotations

import argparse
import json
import hashlib
from contextlib import contextmanager
from functools import lru_cache
import re
from pathlib import Path
from shutil import copy2
from tempfile import SpooledTemporaryFile, TemporaryDirectory
from zipfile import BadZipFile, ZipFile

if __package__:
    from .project_drive import REPO_ROOT, project_drive_root
else:
    from project_drive import REPO_ROOT, project_drive_root


CHARACTER_ID = re.compile(r"chr_[a-z0-9]+(?:_[a-z0-9]+)*")
CREATURE_ID = re.compile(r"(?:cr|ch)[_-][a-z0-9]+(?:[_-][a-z0-9]+)*")
VERSION_ID = re.compile(r"[a-z0-9][a-z0-9_-]*")
LOD_NAME = re.compile(r"(?:^|[_-])(?:game_lod|lod\d*)(?:[_-]|$)", re.I)
BACKUP_FOLDER = re.compile(r"([0-9]{8})_全角色接手備份")
VOLUME_NAME = re.compile(r"part-[a-z0-9-]+\.zip")
SHA256 = re.compile(r"[a-f0-9]{64}")
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def valid_subject(subject: str) -> bool:
    return bool(CHARACTER_ID.fullmatch(subject) and not LOD_NAME.search(subject)
                and not subject.endswith("_03b_blender"))


def exact_file(path: Path) -> bool:
    # Windows accepts mixed-case lookups; the directory entry must have the exact spelling.
    return any(entry.name == path.name and entry.is_file() and not entry.is_symlink()
               for entry in path.parent.iterdir()) if path.parent.is_dir() else False


def safe_directory(path: Path) -> bool:
    if path.resolve() != path:
        return False
    try:
        return any(entry.name == path.name and entry.is_dir() for entry in path.parent.iterdir())
    except FileNotFoundError:
        return False


def references_for(sources: list[tuple[Path, Path, str]]) -> list[dict]:
    return [
        {"path": file.relative_to(root).as_posix(), "origin": origin}
        for directory, root, origin in sources
        if directory.is_dir() and directory.resolve().is_relative_to(root.resolve())
        for file in sorted(directory.iterdir())
        if file.suffix.lower() in IMAGE_SUFFIXES and file.is_file() and not file.is_symlink()
    ]


@lru_cache(maxsize=4)
def read_backup_index(manifest: Path, modified: int, size: int) -> dict:
    # Cache the parsed index only while the manifest revision stays the same.
    rows = json.loads(manifest.read_text(encoding="utf-8"))["files"]
    result = {}
    for row in rows:
        raw = row.get("path", "")
        tokens = raw.split("/")
        if len(tokens) != 6:
            continue
        art, incoming, task, subject, folder, file = tokens
        if (art, incoming, folder) != ("Art", "_incoming", "candidate"):
            continue
        if not VERSION_ID.fullmatch(task) or not valid_subject(subject) or file != f"{subject}.glb":
            continue
        if not VOLUME_NAME.fullmatch(row.get("part", "")) or not SHA256.fullmatch(row.get("sha256", "")):
            continue
        if type(row.get("size")) is not int or row["size"] < 20:
            continue
        result[raw] = row
    return result


def backup_index(bundle: Path) -> dict:
    if not safe_directory(bundle):
        return {}
    manifest = bundle / "manifest.json"
    if not exact_file(manifest):
        return {}
    stat = manifest.stat()
    try:
        return read_backup_index(manifest, stat.st_mtime_ns, stat.st_size)
    except (KeyError, TypeError, ValueError) as error:
        raise OSError(f"Invalid character backup manifest: {bundle.name}") from error


@contextmanager
def verified_backup_model(drive: Path, backup: str, relative: str):
    if not re.fullmatch(r"[0-9]{8}", backup):
        raise FileNotFoundError("Unknown character backup")
    bundle = drive.resolve() / "characters" / (backup + "_全角色接手備份")
    row = backup_index(bundle).get(relative)
    if not row:
        raise FileNotFoundError("Unknown character backup version")
    volume = bundle / "data" / row["part"]
    if not safe_directory(volume.parent) or not exact_file(volume):
        raise FileNotFoundError("Character backup volume unavailable")
    digest = hashlib.sha256()
    with SpooledTemporaryFile(max_size=4*1024**2) as verified:
        try:
            with ZipFile(volume) as archive:
                entry = archive.getinfo(row["sha256"])
                if entry.file_size != row["size"]:
                    raise OSError("Character backup entry size mismatch")
                with archive.open(entry) as model:
                    for block in iter(lambda: model.read(1024**2), b""):
                        digest.update(block)
                        verified.write(block)
        except (BadZipFile, KeyError) as error:
            raise OSError("Character backup entry unavailable") from error
        if digest.hexdigest() != row["sha256"]:
            raise OSError("Character backup entry SHA-256 mismatch")
        verified.seek(0)
        yield verified, row["size"]


def character_candidates(repo: Path, drive: Path) -> list[dict]:
    repo = repo.resolve()
    incoming = repo / "Art" / "_incoming"
    entries = []

    def add(base: Path, task: str, subject: str, snapshot: str = "", legacy: bool = False):
        if not safe_directory(base):
            return
        model = base / f"{subject}.glb"
        if not exact_file(model) and legacy:
            model = base / f"{subject}_03b_blender.glb"
        if not exact_file(model):
            return
        try:
            stat = model.stat()
        except FileNotFoundError:
            return
        append(model, repo, "local", task, subject, snapshot, stat)

    def append(model, root, origin, task, subject, snapshot, stat):
        reference_origin = "drive" if origin == "mounted" else "local"
        references = [(model.parent, root, reference_origin)]
        if origin == "local":
            category = "creatures" if CREATURE_ID.fullmatch(subject) else "characters"
            references.append((drive / category / subject, drive, "drive"))
        entries.append({
            "subject": subject,
            "path": model.relative_to(root).as_posix(),
            "origin": origin,
            "version": task,
            "snapshot": snapshot,
            "modified": stat.st_mtime_ns,
            "revision": f"{stat.st_mtime_ns}-{stat.st_size}",
            "references": references_for(references),
        })

    for task_dir in incoming.iterdir() if safe_directory(incoming) else ():
        task = task_dir.name
        if not VERSION_ID.fullmatch(task) or not safe_directory(task_dir):
            continue
        for role_dir in task_dir.iterdir():
            subject = role_dir.name
            if not (valid_subject(subject) or CREATURE_ID.fullmatch(subject)) or not safe_directory(role_dir):
                continue
            add(role_dir / "candidate", task, subject, legacy=True)
            archives = role_dir / "qa" / "versions"
            if safe_directory(archives):
                for archive in archives.iterdir():
                    if VERSION_ID.fullmatch(archive.name):
                        add(archive, task, subject, archive.name)
        if task == "20261129-temple-light" and not any(
            item["version"] == task and item["subject"] == "chr_warden_temple_light" and not item["snapshot"]
            for item in entries
        ):
            add(task_dir / "candidate", task, "chr_warden_temple_light")

    drive = drive.resolve()
    characters = drive / "characters"
    for category in ("characters", "creatures"):
        directory = drive / category
        for role_dir in directory.iterdir() if safe_directory(directory) else ():
            subject = role_dir.name
            if not safe_directory(role_dir):
                continue
            if category == "characters":
                if not valid_subject(subject):
                    continue
                adoption = role_dir / "目前採用版本.json"
                current = None
                if exact_file(adoption):
                    record = json.loads(adoption.read_text(encoding="utf-8-sig"))
                    if record.get("character") == subject and record.get("status") == "採用":
                        for row in record.get("files", []):
                            name = row.get("name", "")
                            version = record.get("version", "")
                            if (re.fullmatch(re.escape(subject) + r"(?:_03b_blender(?:_[0-9]{8})?)?\.glb", name)
                                    and VERSION_ID.fullmatch(version)
                                    and exact_file(role_dir / name)):
                                current = (role_dir / name, version)
                                break
                models = [current or (role_dir / f"{subject}_03b_blender.glb", "03b_blender")]
            else:
                if not CREATURE_ID.fullmatch(subject):
                    continue
                pattern = re.compile(re.escape(subject) + r"_(?:(juvenile|adolescent|adult|overload|form[1-4])_03b_blender|model_(form[1-4]))\.glb")
                models = [(model, match[1] or match[2]) for model in sorted(role_dir.glob("*.glb"))
                          if (match := pattern.fullmatch(model.name))]
                models.extend((role_dir / name, version) for name, version in (
                    (f"{subject}.glb", "current"), (f"{subject}_03b_blender.glb", "03b_blender"),
                ))
            for model, version in models:
                if exact_file(model):
                    try:
                        stat = model.stat()
                    except FileNotFoundError:
                        continue
                    append(model, drive, "mounted", version, subject, "", stat)
    for bundle in characters.iterdir() if safe_directory(characters) else ():
        match = BACKUP_FOLDER.fullmatch(bundle.name)
        if not match:
            continue
        backup = match.group(1)
        for relative, row in backup_index(bundle).items():
            _, _, task, subject, _, _ = relative.split("/")
            entries.append({
                "subject": subject, "path": relative, "origin": "backup",
                "backup": backup, "version": task, "snapshot": "",
                "modified": int(backup), "revision": row["sha256"],
                "references": references_for([(characters / subject, drive, "drive")]),
            })
    priority = {"local": 0, "mounted": 1, "backup": 2}
    return sorted(entries, key=lambda item: (
        priority[item["origin"]], -item["modified"], bool(item["snapshot"]), item["path"],
    ))


def archive_candidate(repo: Path, task: str, subject: str, version: str) -> Path:
    if not VERSION_ID.fullmatch(task) or not valid_subject(subject) or not VERSION_ID.fullmatch(version):
        raise ValueError("Use a lowercase task/version ID and the existing chr_ character ID")
    incoming = repo.resolve() / "Art" / "_incoming"
    role = incoming / task / subject
    candidate = role / "candidate"
    source = candidate / f"{subject}.glb"
    if not all(map(safe_directory, (incoming, role.parent, role, candidate))) or not exact_file(source):
        raise ValueError(f"Standard full candidate is missing: {source}")
    archives = role / "qa" / "versions"
    if archives.resolve() != archives:
        raise ValueError(f"Archive directory resolves to a different path: {archives}")
    destination = archives / version
    if destination.exists():
        raise ValueError(f"Version already exists: {destination}")
    archives.mkdir(parents=True, exist_ok=True)
    if not safe_directory(archives.parent) or not safe_directory(archives):
        raise ValueError(f"Archive directory must be spelled qa/versions: {archives}")
    # Publish the version atomically after both the model and its references are copied.
    with TemporaryDirectory(prefix=".archive-", dir=archives) as temp:
        staged = Path(temp) / version
        staged.mkdir()
        copy2(source, staged / source.name)
        for view in ("front", "turnaround"):
            for suffix in sorted(IMAGE_SUFFIXES):
                image = candidate / f"{subject}_{view}{suffix}"
                if exact_file(image):
                    copy2(image, staged / image.name)
        if destination.exists():
            raise ValueError(f"Version already exists: {destination}")
        staged.rename(destination)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="Print the same candidate list as the viewer API")
    archive = commands.add_parser("archive", help="Save a candidate as a new named review version")
    archive.add_argument("--task", required=True)
    archive.add_argument("--character", required=True)
    archive.add_argument("--version", required=True)
    args = parser.parse_args()
    try:
        if args.command == "list":
            print(json.dumps(character_candidates(REPO_ROOT, project_drive_root()), ensure_ascii=True, indent=2))
        else:
            print(archive_candidate(REPO_ROOT, args.task, args.character, args.version))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
