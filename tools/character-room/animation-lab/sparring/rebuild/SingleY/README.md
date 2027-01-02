# Single-hand Y review

Y is a comparison sibling of X for port 19831. It reads X, including X's movement aliases, 120 Hz clock, cuts and attack markers. The inherited capture and license ledger remains with SingleQ. No new motion capture or external video was used. This is authored kinematic work on the existing mannequin. W's fitted grip tables and X's connector implementation are dependencies. Production choices, manually marked ranges and fitting assets remain separate.

## Playback

Use linkY to include real recovery, early inputs, repeats and missed windows. Use sourceY for raw per-key comparison. Raw looping can reset a moving clip to its first position. The duel uses the existing hit and decision model, while the comparison room exercises queued edges. X and Y share every departure, duration and resume key. Standalone animations use normal glTF channels. Packed transitions are expanded from edgeView by the comparison player.

## Method

- wheel.py uses cubic time curves with constrained two-link geometry. The fixed point is the tip of each dagger. The optimizer can change the plane of the elbow, distribute forearm rotation and change handle position and blade roll around the tip. No source tip speed is clipped. Takeoff, two cycles, their actual X bridges and landing are fitted together with a periodic consistency term. The all-in-one clip is fitted separately. axial.py searches equivalent whole-turn paths, then apportions local axial motion without moving joints or the blades.
- force.py loads the hips and spine under the striking arm. Both feet are solved against their previous placements. On marked dagger beats the draw precedes the drive. The hit stays locked. The pull follows the working axis, braking into recovery. Keep X withdrawal if the added travel would shorten the attack, violate reach or slow an existing peak.
- balance.py approximates mass from segment witnesses including visible props. In each connecting interval a constrained least-squares solve redistributes the center of mass between the two preserved tangents, with supporting leg IK. It keeps the original transfer if it cannot improve the mass trace under the root impulse constraint. Some nearly folded elbows use an outward approach during the transfer. No retiming or global low-pass filter is applied to the strikes.
- Build and audit run under the independent worker and interruption watcher in job.py. The earlier failed job in progress.log is a historical naming conflict in the builder. Subsequent passes have their own completion markers. Only the final JSON and matching bank hashes describe the delivered version.

## Reading the evidence

1. clips.csv compares the primary active track. amplitude.csv covers both visible weapons in dual actions. Each row records tip arc length and 3D bounding diagonal from keys plus midpoints, native peak speed, speed entering the event key, and reach. Tick and length equality are checked. Use 0.01 percent relative tolerance for readback and changes to the interpolated midpoint of a reoriented blade.
2. strokes.csv measures peak projected launch speed in the previous 12 intervals, through speed at the marker and peak withdrawal speed in intervals +6 to +17. amplitude.csv compares axial drive from −14 to the marker and pull from +5 to +16. Measurements use metres and seconds. lanes.csv checks alignment and cut direction separately.
3. wheel.csv includes both hands and all connected edges. Bend is the angle between local long axes. Axial excursion is the range of accumulated local rotation increments projected on the parent axis. Step uses half-interval angular rates expressed in degrees per native interval. winding.csv includes all other arm bones. These are rig diagnostics, not clinical angles.
4. balance.csv and the mass NPZ files contain the two center estimates. Each NPZ array has X xyz followed by Y xyz in metres. Peak and RMS refer to the norm of the third difference at 120 Hz in mm. Compare standalone and connecting intervals separately. seams.csv and seams-X.csv record both ends, including the step change in pelvis-relative wrist and tool velocity. Those columns can increase despite improved interior support. Near-floor shoe travel includes pivots. It is slightly higher across standalone actions. Some peak joint increments rise. Review the individual values rather than treating every striking impulse as shake.
5. paths.csv covers the complete ordered graph by composition of shared edges, including full recovery. edges.csv includes the adjacent keys in elbow and wrist third differences. Existing frame NPZ layout follows SingleW. Reopening samples native keys and half keys, at 240 Hz for standalone actions and 480 Hz for transitions. Contact is a finger-to-faceted-handle and mounted-box screen. It cannot certify full mesh clearance, cloth or opponent contact.
6. playback.json and cycles.json cover selected real chains, version changes, missed inputs, repeats, and browser materialization of every packed transition. The two-view screenshots are samples. Not all combinations received visual review. No Unity or production clothing acceptance.

## Reproduction

Run from tools/character-room/animation-lab/sparring/rebuild with the existing 19831 room and 19383 dedicated test browser. The archive is evidence for this checkout. The controls are already installed. To regenerate Y, job.py check publishes new Y banks while retaining different prior trial bytes. Use job.py audit for readback only.

    python -B SingleY/job.py audit
    python -B SingleY/report.py
    python -B SingleY/ledger.py
    python -B SingleY/inspect_y.py
    python -B SingleY/stroke_test.py
    python -B SingleY/seams.py
    python -B SingleY/winding.py
    python -B SingleY/screen.py
    node SingleY/cycles.cjs
    node SingleY/play.cjs
    node SingleY/look.cjs
    python -B SingleY/verify.py

