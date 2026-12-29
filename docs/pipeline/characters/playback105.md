# Amemori live physics

## Resume

Run `python -B tools/acg-character/resume_live105.py` from the repository root. It reads archived evidence even if `RUN_LIVE` is set. Add `--require-pass` for a failing exit code until a completed sweep passes both live trials. A normal audit can succeed while the performance goal remains open.

[Room 105](http://127.0.0.1:18906/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move) is the reproducible live starting point. Verify the latest sweep before selecting a successor. Use Silk 92 for geometry, [95 and 96](playback96.md) for clock history and 99 for the live control. Keep Release separate.

The user requires sustained current-pose simulation with unchanged physics and rendering. Exclude [100](playback100.md) and its finite buffer. Its four seconds at 30 FPS took about 22 seconds to prepare and advanced zero new physics steps during presentation. Stored poses, forced queue draining and repeated redraws cannot satisfy the live gate.

## Evidence

The unprofiled clock105a trials used Chrome at 1160 × 820, DPR 1, continuous climbing, the complete default outfit and pack, 706 draw calls and 855,490 triangles. Each ran for at least 20 wall seconds after 90 warmup steps. Every observed frame advanced one physics tick. The trial order was 105, 104, 99 under varying CPU load.

| Room | Completed frames and steps | FPS | Speed | Median / p95 ms | Debt seconds |
|---|---:|---:|---:|---:|---:|
| 105 | 206 | 10.289 | 0.3430× | 92.2 / 132.6 | 7.700 → 20.855 |
| 104 | 203 | 10.149 | 0.3383× | 97.3 / 108.1 | 8.155 → 21.380 |
| 99 | 118 | 5.890 | 0.1963× | 170.5 / 178.1 | 15.461 → 31.582 |

All three failed sustained playback. The small 104–105 difference does not establish a reliable winner. The short 105 trial measured a 0.15 ms mean ray wait. The sustained run measured 7.80 ms. Reprofile before committing to another scheduling change.

Room 105 spent 13.38 ms draping, 18.00 ms finishing sleeves, 11.71 ms fitting the skirt, 3.18 ms on accessories, 16.18 ms on profiles and rays after the join, 11.73 ms completing contacts and 7.49 ms rendering per completed step. These main-thread intervals already include overlapping work. Measure the combined sleeve, skirt and contact costs against the 33.33 ms budget. Eliminating the join alone cannot close the gap.

## Solver history

| Version | Reusable change and failure boundary |
|---|---|
| [97](playback97.md) | Keep binary64 working arithmetic, Float32 stores and exact triangle tests. A single timeout once disabled the worker for the whole session. The early capacity missed roughly 89,000 active faces. Check actual completions and local fallbacks. |
| [98–99](playback100.md) | Split independent vertex ranges and contact channels. Keep coupled strain and tension ordered. Stream current garment transforms into Wasm. Preserve the general path for unsupported layouts. |
| 101 | Cache stable weight groups and separate sleeve link buffers. Alternating sleeves evicted a single buffer each step. Recompute the 7,698 matrix groups for 35,519 accessory vertices per pose. Keep ordered leaves, padded bounds and original comparisons at threshold cases. |
| 102 | All 103 states matched. The seventh 30 Hz PNG differed at (129,102) by one level in red and blue. Keep the run rejected. No cause was established. |
| 103–104 | Restart from 101. Overlap body corrections with sleeve setup and join before body sampling. Combine current-pose chest projection, hierarchy refit and rasterization with skirt work. Preserve the fallback and wake overdue ticks without dropping debt. |
| 105 | Copy collision inputs before ornament deformation. Prepare the profiles before joining the hierarchy. Preserve the order of the rail and seam solves. |
| 106–109 | Compare leaf widths and strict SIMD builds. A parallel ray can be rejected early only when strictly outside a slab with safe remaining axes. Test equal bounds and uncertain directions. Read measured results from the audit. |

For 99, 101, 103, 104 and 105, 10/30/60 Hz inputs produced 103 matching state samples and 54 matching 320 × 320 PNGs per version. Each rate included 90 ticks, two climb wraps, a 300 ms gap and switches through forge, run, walk and climb. Parity covers phase, bone and visible buffer hashes and dynamic loads. Hidden contact depths, full-resolution visual acceptance, interrupted velocity continuity and other outfits remain separate checks.

Room 106 passed parity but measured 10.787 and 13.515 FPS in the two candidate trials. Both gained over 11 seconds of debt. Room 107 failed the 10 Hz image comparison. Retain that rejection without attributing the cause to SIMD. Consult the audit for later trials.

## Recovery and automation

- Read [worker rules](../../../.agents/skills/character-room-review/SKILL.md#parallel-solvers) before changing scheduling. Keep generated rooms, GLBs, receipts and failed experiments together under `Art/_incoming/astraArt18/fitting/rain82perfNN`. Use the [local Zig setup](playback97.md#reproduction). A builder can overwrite evidence. Use a new sibling for changes.
- The live branch is 99 → 101 → 103 → 104 → 105. Room 104 also imports the 102 kernel sources. Preserve both branches. Start only a missing 105 server with `python -B tools/acg-character/wasm105.py --serve`. Check the served hashes and mount before editing.
- For a fresh trial reuse the dedicated Chrome via `ROOM_CDP_PORT`. Verify room 99 on 18900. Run sequentially with new output names. The archived sweep uses 99, candidate, candidate, 99. Use `python -B tools/acg-character/test_live105.py` to test scoring without a browser.
- The sweep directory is `Art/_incoming/astraArt18/fitting/live106`. Open `index.html` for progress. Inspect `events.log`, `worker.log`, `pids.json`, `results.json` and any `alert.txt`. A last event or PID alone cannot prove liveness. Match process command lines, surviving child processes, ports and output ownership before restarting. Never rerun the fixed sweep over existing output folders.
- The watchdog alerts on a worker exit, ten minutes without progress or exhaustion below target. It does not retry failed jobs. Its stale-progress warning does not terminate the worker. Stop manual polling after verifying startup and alerts unless supervision is requested.
- The job stops at the first qualifying pair or after four variants. Temporary servers stop after each trial. To reopen one, run `python -B tools/acg-character/sweep106.py serve ABSOLUTE_ROOM_DIRECTORY`. No trial promotes Release.
- [Scoring](../../../tools/acg-character/sustain105.py) requires at least 30 distinct updated renders/s, 30 ticks/s, absolute speed error below 0.003 and debt growth at most 1 ms. The last two tolerances are study settings. The original worker counted all paints. The audit also checks each interval and rejects a claimed pass that depends on repeated poses. Report raw speed and debt even after a pass.
