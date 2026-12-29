# Drive skeleton playback

From the repository root, run `python -B tools/acg-character/drive_motion.py --serve` and open [the fitting room](http://127.0.0.1:18844/). This stages the verified 81c3pack player for Roen and Yeh with the 82cpack refit for Amemori. Their GLBs match across these stages. The launcher verifies the player difference and starts with hair and equipment visible. The original room and selection remain unchanged.

The local 2026-12-22 snapshot lives in Art/_incoming/astraArt18/fitting/drive83. Rebuild before serving with the following command if the generated catalog is absent or the Drive inputs change. Python requires NumPy and SciPy.

~~~powershell
python -B tools/acg-character/drive_motion.py --build 'G:\我的雲端硬碟\project\cosmos_chimera_forge\characters\_motion_video_references'
~~~

The catalog keeps separate formats, versions and ZIP members. It includes 1,066 loose GLBs, 766 loose BVHs and 110 archived skeletal files. The 166 socket-only and FX-only files have no human rig. Their paths are listed under support in motions.json. Generated buffers share storage by content. Filter by name, version, batch or file extension. Sequential playback follows the filtered order. The player uses the original mixer, transport, garment controls and camera.

Run `node tools/acg-character/test_drive_motion.cjs` after staging. The December 22 run checked 5,826 clip/recipient pairs, including 51 fixed poses from 17 files. The original 63c integration displayed eight track layouts per role. Playback uses recipient bind axes and scaled hip travel relative to the initial horizontal origin. It samples source key times and interpolates the resulting rotations. It does not reproduce source scale animation, independent socket translations, source props or FX. There is no per-clip foot locking, hand contact solve or cloth acceptance. The snapshot is local and requires an explicit rebuild to incorporate newer Drive files.


## Action buttons

The motion panel groups 1,942 source entries by 561 exact action IDs. Only container suffixes, duplicate copy numbers and packaging suffixes are removed. Prefer the unified v5 combined GLB and retain all versions in the picker. Directional variants stay separate. The crouch recovery button selects chr_crouch_exit. The get-up clip has its own button. Roll-to-idle is dimmed without a Drive source. The T-pose to idle test is available on all three fitting characters independently of Drive. Roen and Yeh interpolate their own bind transforms and idle sample at zero seconds. Amemori retains the authored sleeve cycle and both garment grids. All use the same 6.2-second timing. The four-view control uses the same lookup for run, roll, jump and crouch recovery. The local player retains studio-specific controls. Baked garment grids authored for other clips are not a validation of these imported poses.
