"""Resolve the project's Drive folder from a checkout-local mount setting."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHARACTER_TOOLKITS = Path("pipeline/blender-anime-character/toolkits")
LEGACY_DRIVE_DIR = REPO_ROOT / "Drive"
MOUNT_SETTING = LEGACY_DRIVE_DIR / ".root"


def mounted_drive_root() -> Path | None:
    try:
        configured = MOUNT_SETTING.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return None

    root = Path(configured)
    if not root.is_absolute() or not root.is_dir():
        raise RuntimeError(f"Project Drive mount is unavailable: {configured!r}")
    return root.resolve(strict=True)


def project_drive_root() -> Path:
    configured = mounted_drive_root()
    if configured is not None:
        return configured
    # A toolkit opened directly on the Drive mount already has the project above it.
    if len(REPO_ROOT.parents) >= 4 and tuple(REPO_ROOT.parent.parts[-3:]) == CHARACTER_TOOLKITS.parts:
        return REPO_ROOT.parents[3]
    return LEGACY_DRIVE_DIR.resolve()
