# Amemori playback 97

[Open the separate climbing study](http://127.0.0.1:18898/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=climb_move). Keep [96](playback96.md) as the fixed-step control. Release stays unchanged.

## Solver

The builder pins the 96 player and copies its GLBs. The loopback server isolates the study for SharedArrayBuffer. A dedicated worker rasterizes the posed garment into a 360 × 680 Float32 height map in triangle order. The main thread builds the chest-space hierarchy, tests rays and prepares all six strip profiles while it runs. Each side has its own Wasm instance. The ready flag publishes only a complete map. When a job misses the 14 ms wait limit the main thread repeats that job using the same inputs. Subsequent steps use a separate input buffer until the worker finishes. Over-capacity poses keep the original JS index and raster. The wait can itself delay presentation.

The C kernels use binary64 calculations with contraction disabled. They preserve the five sequential sleeve constraint passes, original substeps, support transforms and 14 ordered rail iterations. No pose cache, reduced collision density, skipped simulation ticks or quality switches are used.

## Reproduction

From the project root, with the existing dedicated Chrome CDP port in ROOM_CDP_PORT, use the following commands. The local build uses ziglang 0.14.1 installed under Art/_incoming/astraArt18/fitting/zig97. Only rebuild after checking the stored evidence. Start the server only if missing.

```powershell
python -B tools/acg-character/wasm97.py
python -B tools/acg-character/wasm97.py --serve
```

Check the archived evidence without a browser.

```powershell
$d='Art/_incoming/astraArt18/fitting'
node tools/acg-character/test97.cjs "$d/rain82perf97/kernel.wasm" "$d/rain82perf96/studio.js"
python -B tools/acg-character/check97.py
```

For a fresh comparison with the same binaries and both servers running, choose an unused name in place of fresh97.

```powershell
Set-Location tools/acg-character
python -B -c "import verify_fixed96 as v; v.replay(v.BASE/'rain82perf97','fresh97')"
python -B check97.py --name fresh97 --run-live
```

## Evidence

The checkD runs at 10, 30 and 60 Hz match both archived controls at 33, 35 and 35 observations. Each includes 90 fixed steps, a 300 ms display gap, two climb wraps and interruptions into forge, run, walk and climb. All 54 scaled PNGs match byte for byte. Checks cover 717 visible mesh position and normal hashes per observation, bone hashes, phase, clock and 90 dynamic components. The kernel test also checks 128 randomized ordered rail solves against 96 and probes boundary hits, parallel rays and sleeve exclusion. These checks do not establish full-resolution approval, every hidden contact depth, continuous transfer across switches, background resume or all outfit combinations.

The cpuD profile includes transport checks. It recorded 27 worker maps, five local maps, 192 rail solves and 428 sleeve substeps. Early cpuA lost the worker after a timeout. cpuB exceeded the first capacity limit and cpuC often missed the early join. Retain these attempts separately. Attachment drawing and body bend deformation remain major costs outside the shoulder kernels.

## Live climbing

Chrome on Intel Arc 130V at 1160 × 820, DPR 1, original outfit and pack. Each run used 20 warmup callbacks and 40 measured intervals, 706 draw calls and 855,490 triangles. Paints count completed viewer renders, not monitor scanout. Pause, single step and replay were checked after each run.

| Order | Version | Paints and steps/s | Speed | Callback median / p95 ms | Debt s |
|---|---|---:|---:|---:|---:|
| 1 | 96 | 4.80 | 0.160× | 194.6 / 213.7 | 5.781 → 9.448 |
| 2 | 97 | 5.22 | 0.174× | 180.6 / 202.2 | 4.272 → 7.871 |
| 3 | 97 | 5.38 | 0.179× | 85.9 / 189.5 | 4.295 → 7.350 |
| 4 | 96 | 4.78 | 0.159× | 195.3 / 219.2 | 4.730 → 8.587 |

Mean throughput increased from 4.787 to 5.297 paints/s (+10.6%). The two candidate runs including transport checks used 53 worker maps and one local map. Other CPU load varied. This short paired comparison does not establish a sustained gain. Both runs accumulated debt. **30 FPS and real-time playback failed.** No adoption.
