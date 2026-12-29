# Amemori 227 local study

The 155 cut and all action data are unchanged. This is a local player on 19027. Preserve Release. See [223](cloth223.md) for material derivation. Reuse Chrome on 19383. Validation runs through validate215.py with CLOTH_STUDY=227. Open validation227/status.html under rain82cloth227. Do not start a duplicate.

## Evidence and selection

223 finished 162 samples across six clips with zero detected sleeve-arm triangle intersections. Against 217 the maximum width deviation on swim dropped from 81.15 to 10.60 mm. Pickup increased from 4.22 to 12.95 mm. Run step 21 panel 0 gained 42.56 mm even though the clip maximum increased by just 3.14 mm. Inspect per-panel changes. This is not a full motion or visual pass.

224 did not reduce total time in the paired coupled projection benchmark. Keep that experiment out of the player. 225 ports the existing signed-area and gauge constraints to the same WebAssembly module. The paired test on 223 compared the field of every candidate in 168 passes, including discarded states. In that run the summed pair timings were 3051 ms and 943 ms. These are stage totals under competing workload, not frame times. 226 reuses arm points and bins only until the next advance. test_pose226.cjs checks repeated queries and changed poses against 223. For both 217 and 223 the extracted 225 and 226 fine-grid tests reproduced all 121524 positions in the 13 matched samples with zero peak error. Evidence is in rain82cloth223/wall225-*.json and pose226-*.json. This checks the fine grid, not the new particle trajectory.

227 uses the same area-weighted mass and angular hinges as 223 with compression, shear and cross-section orientation factors 0.7, 0.6 and 0.5. No action names enter these choices. Compare the mounted hold in rain82cloth217/compareHolds.html. The player's left sleeve still bunches during impact. The provisional tips sit 54.5 and 77.3 mm higher than 155. Thickness, motion and continuous playback still require evaluation. No real-time claim.

## Reproducible build

Compile using cloth227.py. The unstripped temporary 227 trial had source directory paths in debug sections. Stripping them left the 39496 executable and data bytes identical in two independent build directories. The player hash is 46175f60daecd116840237b0469e0f029218a779e73e6d3d45eca5bd1d1f3168. Validation compares the 61 mounted step records to the temporary measurement before closing. The 223 raw hold was removed only after verifying the standalone frames and exact measurement reconstruction. Keep shared model links immutable.
