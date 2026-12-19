# Motion 36 Release

On 2026-12-18 the user adopted the integrated three-character motion viewer as Release. Use the matching viewer for runtime corrections. Keep procedural trial equipment out of character and player data. The source BLEND selections remain independent. Known quality failures remain open.

## Restore

1. Resolve the Drive project root using `tools.project_drive.project_drive_root()`. Read `characters/MotionRelease.json` and match it against [the release receipt](motion36-release.json). For this specific release the archive lives at `characters/20261218-Motion36Release/20261218-Motion36Release.zip`. If a newer pointer exists, preserve it.
2. Confirm the SHA-256 of the ZIP against the receipt before extracting into an empty directory. The archive contains the complete viewer and its evidence. Verify relative paths and hashes with the command below from this project. Do not extract over a working version.
3. Start `Art/_incoming/current/pass36/Open-Tryon.ps1` from the restored tree or use Python 3.11 to run the bundled `server.py` there. Open the local viewer at http://127.0.0.1:18336/ and the adjacent `index.html` for review. Use a free port or stop your own conflicting viewer first.
4. Use [motion lessons](motion-lessons.md) for the original test boundaries. Its unaccepted status describes QA. Release selection is recorded separately. The six main and LOD1 playback runs each exercised 38 scenes after extraction. This does not certify collision safety.

```powershell
python -B tools/acg-character/verify_motion_release.py --root .
```

Pass the extracted project root for an isolated restore. The receipt pins the exact manifest. Check changes in a separate revision. The prior numbered folders still present locally hold dependencies, reference inputs or audit support. Preserve `fresh/yeh_chengxi/runtime` for the local Numba checks. The portable bundle requires a compatible local toolchain for new scans.

## Local cleanup

The retained local release records are under `Art/_incoming/current/release36`. Use `manifest.json` for the input inventory, `QA.json` for known defects and `repair-sources.zip` for historical repair methods. The historical scripts are reference material only. Do not run earlier publish or deletion scripts. Check `cleaned.json` for removed counts and skipped paths. The duplicate local ZIP, nine pose-matrix binaries and their nine `extra.json` metadata files were removed after their hashes matched the recorded archive. The saved summary inspector remains usable; restore the matching archive to an isolated tree before rerunning geometry scans. Paths and hashes are in `Art/_incoming/release-room/cleanup-motion36-*.json`. The Drive archive is the recovery copy; the cleanup receipt is `Art/_incoming/release-room/cleanup-motion36-archive.json`.
