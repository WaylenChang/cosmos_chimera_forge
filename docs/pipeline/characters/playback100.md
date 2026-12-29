# Amemori playback 98–100

[Room 100](http://127.0.0.1:18901/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move) is historical. Its optional `preview100` control precomputes 120 ticks and displays 121 stored poses. Cancellation returns to the last solved pose. Exclude this branch from [live solver acceptance](playback105.md#resume).

## Implementation

* [97](playback97.md) supplies the original fixed clock, seat worker and controls. All versions retain the same models and rendering. The selected Release is unchanged.
* 98 adds a second worker. Two Wasm instances share a vertex arena and use private stacks. The foreground claims unstarted work when a worker is late. Already claimed writes complete before reuse. Both threads apply the accessory transforms, limb correction and independent contact displacement channels. Float32 stores remain at the original boundaries. Ordered sleeve strain and cross-panel tension execute in Wasm with the same directional passes and seam synchronization. Shoulder and hip easing and other dependent JS operations remain in the original sequence.
* 99 streams visible garment positions, skin data and current transforms to Wasm. It projects the chest samples and emits ray faces and raster coordinates in original face order. Unsupported layouts use the previous path. The 97 raster worker and exact ray tests remain active.
* 100 adds only the preview transport. It stores the posed buffers, node transforms, morphs, camera projection and manually driven matrices. A separate audit re-renders sample poses and compares lossless canvas PNGs after timing. The first experiment previewA missed five of six comparisons. PreviewB and C use the corrected player. No cache frame counts toward live physics throughput.

## Verification

The existing dedicated Chrome session used 1160 × 820 at DPR 1, the full climbing outfit with pack, 706 draw calls and 855,490 triangles. The live order was 100, 97, 97, 100 with 20 warmup callbacks and 40 measured intervals per run. The trials were short and competing CPU load varied. Completed viewer draws are counted separately from callbacks. They do not measure panel scanout.

| Room | Paints/s and ticks/s | Speed | Callback median / p95 ms | Debt s |
|---|---:|---:|---:|---:|
| 100 | 8.38 | 0.279× | 111.0 / 129.4 | 5.550 → 8.147 |
| 97 | 4.61 | 0.154× | 188.2 / 238.1 | 5.499 → 9.728 |
| 97 | 5.09 | 0.170× | 176.8 / 213.3 | 5.036 → 8.785 |
| 100 | 5.38 | 0.179× | 155.4 / 217.8 | 4.509 → 8.026 |

Mean live throughput increased from 4.85 to 6.88 paints/s in this comparison. Both 100 measurements accumulated debt. **Live 30 FPS and 1× failed.** The worker counters include pause, step and replay checks after the measured intervals. The profile runs cpu98a and cpu99a show significant remaining costs in accessory matrix preparation, ordered tension, hierarchy construction and garment projection.

The 98 parityA and 99 parity99a runs match 97 checkD and the earlier controls at 10, 30 and 60 Hz. Each rate advanced 90 ticks through two climb wraps, a 300 ms display gap and transitions through forge, run, walk and climb. Per version, 103 observations agree on phase, time, bone hashes, 717 visible geometry records and 90 dynamic components. All 54 scaled PNGs agree. The audit removes the two preview insertions from 100 and compares the remaining bytes with 99. These checks do not certify all hidden contacts, other outfits, all gestures or independent physical accuracy.

| Four-second preview | Preparation | Paints/s | Speed | p95 / max interval ms | Full canvas matches |
|---|---:|---:|---:|---:|---:|
| B | 21.767 s | 30.042 | 1.0014× | 40.61 / 42.43 | 6/6 |
| C | 22.665 s | 30.049 | 1.0016× | 36.42 / 47.48 | 6/6 |

Each run retained 835,529,096 bytes of tracked arrays (about 797 MiB, excluding other overhead). Preparation includes six full-resolution PNG captures in audit mode. The sampled frames are 0, 1, 30, 60, 90 and 120. Both sessions displayed all 121 poses and averaged the target cadence, with individual intervals exceeding 33.3 ms. They measured zero additional physics steps during buffered presentation.

## Reproduction

From the project root run `python -B tools/acg-character/check100.py` to validate local evidence. The study directories are under `Art/_incoming/astraArt18/fitting/rain82perfNN`. Keep evidence with its matching generated player. Builders use the [97 Zig installation](playback97.md#reproduction). Run wasm98.py, wasm99.py and wasm100.py in order only when rebuilding. Start only a missing room with `python -B tools/acg-character/wasm100.py --serve`.

For new measurements set ROOM_CDP_PORT to the existing dedicated session, use unused evidence names and run sequentially from tools/acg-character. Use `python -B check_preview100.py NEW_NAME --run` for a full-size preview audit, `python -B profile98.py NEW_NAME 100` for CPU profiling and `python -B -c "from profile98 import run,BASE; run(BASE/'rain82perf100','NEW_NAME',False)"` for live timing without profiling.
