# Astra Review26 · secondary motion

Local viewer candidate only. The selected Release and Review25 GLBs remain unchanged. Review25 recovery.log recorded validated receipts. The 948 plays belong to that control.

Use the [Review25 staging procedure](astra25.md#stage-a-replay) with a fresh sibling. Before serving it run `python -B tools/acg-character/install_astra26.py $next`. With the existing dedicated session run `node "$next/test26.cjs" detail roen yeh_chengxi amemori_sumiha`. The locally served stage under Art/_incoming/astraArt18/fitting/review26 uses port 18356. See served.json, *-shots.json, before/ and *-motion26.json there. Ignore the initial before/*-body.jpg captures because wardrobe reset selected dressed. The revised body captures select body after reset.

The stage applies view-local geometry after knee and grip handling. Wardrobe swaps restore original buffers, so rebuild the overlay on replacement. The hair response uses a shared head-space displacement field per character. The sleeve opening follows the lower arm with an elbow blend. Morph length defines the drape pivot. Roen uses separate pivots for the pass, pocket tapes and rear straps. Yeh's front arc, trim and badge use a static fit. Acceleration, damping, pivot positions and travel limits are estimates.

## Evidence and limits

Three roles, two styles, idle, walk, run, get-up and trap placement with props off. At 30 Hz up to two seconds per clip, 374 samples per role. Repeated timestamps and rewind returned zero offset drift. Sampled original running hair displacement from bind geometry reached 8.6 mm for Roen, 13.9 for Yeh and 10.2 for Amemori. Roen reached 17.1 mm at the pass, 30.2 and 39.7 at the pocket tapes and 52.8–54.0 at the rear straps. These are local vertex changes, including gravity. The pack maximum includes badge relocation. The cuff metric checks the prescribed forearm transform, not clearance. Peak values are internal spring states.

The front gap narrowed in the matched side view. Inspect the strap under raised arms and the shirt at the lower back. Check sleeve compression against the torso, hip and wrist during deep bends. Hair tips and trim can still cross adjacent surfaces. No general collision solver, complete triangle scan, interruption continuity proof, second LOD, Unity validation or adoption.
