"""Publish and verify the project-wide character toolkit on the mounted project Drive."""

from __future__ import annotations

import argparse
from hashlib import file_digest
import json
from pathlib import Path
from shutil import copyfileobj
from tempfile import NamedTemporaryFile

if __package__:
    from .project_drive import CHARACTER_TOOLKITS, REPO_ROOT, project_drive_root
else:
    from project_drive import CHARACTER_TOOLKITS, REPO_ROOT, project_drive_root


RELEASE = "v8"
MANIFEST = Path("tools/acg-character/v8-toolkit-sha256.json")
SKILL_ROOT = Path(".agents/skills")
SHARED_FILES = tuple(map(Path, (
    "character-skill-demo.html", "character-viewer.js", "character-style05.js", "catalog.js", "start_local.ps1",
    "tools/character_candidates.py", "tools/local_server.py", "tools/project_drive.py",
    "tools/sync_character_toolkit.py", "vendor/three.min.js", "vendor/GLTFLoader.js",
    "tools/acg-character/共用角色工具.md", "tools/acg-character/loft.py",
    "tools/acg-character/mesh_contacts.py", "tools/acg-character/garment_physics.py",
    "tools/acg-character/rigid_accessory_contact.py", "tools/acg-character/garment_glb_tracks.py",
    "tools/acg-character/resources/yeh-stage-one.blend", "tools/acg-character/resources/yeh-stage-one.json",
    "tools/acg-character/compact_review.py",
    "tools/acg-character/strand_dynamics.py", "tools/acg-character/review_iterations.py",
    "tools/acg-character/character_profile.py",
    "tools/acg-character/character_fbx.py",
    "tools/acg-character/character_unity.py",
    "tools/acg-character/character_roster.py",
    "tools/acg-character/specs/roster.json",
    "tools/acg-character/unity/Editor/CharacterPackageImport.cs",
    "tools/acg-character/unity/Editor/CharacterMorphImport.cs",
    "tools/acg-character/character_unity_morph.py",
    "tools/acg-character/character_motion_screen.py",
    "tools/acg-character/character_skin_turns.py",
    "tools/acg-character/character_shell.py",
    "tools/acg-character/character_twist.py",
    "docs/character-reviews/shared-review.md",
    "docs/character-reviews/timeline.md",
    "docs/character-reviews/unity-freshness.md",
    "tools/acg-character/character_review_scope.py",
    "tools/acg-character/character_timeline.py",
    "tools/acg-character/character_unity_freshness.py",
    "tools/acg-character/character_face.py",
    "tools/acg-character/character_rig.py",
    "tools/acg-character/human_deformation.py", "tools/acg-character/test_human_deformation.py",
    "tools/acg-character/arm_sections.py", "tools/acg-character/rebake_character_fabric.py",
    "tools/acg-character/character_wardrobe.py",
    "tools/acg-character/character_variant.py",
    "tools/acg-character/character_face_transfer.py",
    "tools/acg-character/character_outfit.py",
    "tools/acg-character/多角色生成.md",
    "tools/acg-character/build.py",
    "tools/acg-character/acg_face.py",
    "tools/acg-character/acg_hair.py",
    "tools/acg-character/acg_outfit.py",
    "tools/acg-character/acg_parts.py",
    "tools/acg-character/acg_props.py",
    "tools/acg-character/acg_render.py",
    "tools/acg-character/acg_swing.py",
    "tools/acg-character/specs/README.md",
    "tools/acg-character/specs/chr_amemori_sumiha.json",
    "tools/acg-character/specs/chr_roen.json",
    "tools/acg-character/specs/chr_yeh_chengxi.json",
    "tools/acg-character/specs/profiles/yeh.json",
    "tools/acg-character/specs/profiles/roen.json",
    "tools/acg-character/specs/profiles/sumiha.json",
    "tools/acg-character/split_motion_reviews.py",
    "tools/acg-character/contact_review.py", "tools/acg-character/specs/yeh-strand-dynamics.json",
)))


def digest(path: Path) -> str:
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def contained(root: Path, relative: Path) -> Path:
    path = root / relative
    if relative.is_absolute() or ".." in relative.parts or path.resolve() != path:
        raise ValueError(f"Invalid toolkit path: {relative}")
    return path


def release_files() -> dict[Path, str]:
    previous = json.loads(contained(REPO_ROOT, MANIFEST).read_text(encoding="utf-8"))
    skill_files = {
        file.relative_to(REPO_ROOT)
        for skill in (REPO_ROOT / SKILL_ROOT).iterdir()
        if (skill / "SKILL.md").is_file()
        for file in skill.rglob("*")
        if file.is_file() and file.suffix in {".md", ".json", ".yaml"}
    }
    # Carry forward the declared v8 resources alongside the current viewer and skills.
    files = set(SHARED_FILES) | skill_files | {Path(name) for name in previous}
    result = {}
    for relative in sorted(files, key=Path.as_posix):
        source = contained(REPO_ROOT, relative)
        if source.is_file():
            result[relative] = digest(source)
        elif relative.suffix in {".blend", ".zip"} and relative.as_posix() in previous:
            # Historical large assets are already on Drive and can be absent from a checkout.
            result[relative] = previous[relative.as_posix()]
        else:
            raise FileNotFoundError(f"Missing project toolkit file: {relative}")
    return result


def publish(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.is_file():
        # Updating the existing mounted file preserves its Drive ID and sharing.
        with source.open("rb") as input_file, destination.open("r+b") as output:
            copyfileobj(input_file, output)
            output.truncate()
    else:
        with source.open("rb") as input_file, destination.open("xb") as output:
            copyfileobj(input_file, output)


def update_text(destination: Path, data: bytes) -> None:
    if destination.is_file() and destination.read_bytes() == data:
        return
    with NamedTemporaryFile() as source:
        source.write(data)
        source.seek(0)
        # Use the existing target object for Drive readback and revision history.
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("r+b" if destination.exists() else "xb") as output:
            copyfileobj(source, output)
            output.truncate()


def compatibility_entry() -> bytes:
    base = f"toolkits/{RELEASE}"
    return f"""---
name: blender-anime-character
description: 從專案 Drive 開啟共用的 Blender 角色製作與驗收工具。
---

# 專案角色與宙獸技能

由[現行角色 SKILL]({base}/.agents/skills/blender-anime-character/SKILL.md)進入。擴充遊戲動作使用[現行動作 SKILL]({base}/.agents/skills/blender-game-motion-extended/SKILL.md)。

宙獸使用[設計與形態技能]({base}/.agents/skills/agc-creature-design/SKILL.md)或[模型修復 SKILL]({base}/.agents/skills/agc-creature-repair/SKILL.md)。工具包內的專案技能與參考文件由本機工作區同步至 Drive。

各角色沿用[共用工具索引]({base}/tools/acg-character/共用角色工具.md)及同一[角色 GLB 檢視器]({base}/character-skill-demo.html)。在工具包根目錄執行 `start_local.ps1`，從頁內角色與版本選單選擇模型。

此層的 `scripts/` 與 `references/` 是歷史資料。工作流程使用工具包內相對路徑。
""".encode("utf-8")


def run(sync: bool) -> None:
    drive = project_drive_root()
    toolkit = contained(drive, CHARACTER_TOOLKITS / RELEASE)
    if not toolkit.is_dir() or toolkit == REPO_ROOT:
        raise ValueError("Run from the local project with the existing mounted Drive toolkit available")
    files = release_files()
    checked = 0
    changed = 0
    for relative, expected in files.items():
        source = contained(REPO_ROOT, relative)
        target = contained(toolkit, relative)
        actual = digest(target) if target.is_file() else None
        if sync and actual != expected and source.is_file():
            publish(source, target)
            changed += 1
            actual = digest(target)
        if actual != expected:
            raise ValueError(f"Drive toolkit SHA-256 mismatch or missing file: {relative.as_posix()}")
        if source.is_file():
            checked += 1

    manifest = (json.dumps({p.as_posix(): h for p, h in files.items()}, ensure_ascii=False, indent=2)
                + "\n").encode("utf-8")
    alias = compatibility_entry()
    documents = (
        (contained(REPO_ROOT, MANIFEST), manifest),
        (contained(toolkit, MANIFEST), manifest),
        (contained(drive, CHARACTER_TOOLKITS.parent / "SKILL.md"), alias),
    )
    for document, expected in documents:
        if sync:
            update_text(document, expected)
        if not document.is_file() or document.read_bytes() != expected:
            raise ValueError(f"Toolkit index or entrypoint mismatch: {document}")
    print(f"Verified {checked} local/Drive SHA-256 matches and {len(files)-checked} Drive-only historical assets.")
    if sync:
        print(f"Published {changed} changed toolkit files; verified both manifests and the Drive entrypoint.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("sync", "verify"))
    args = parser.parse_args()
    try:
        run(sync=args.command == "sync")
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
