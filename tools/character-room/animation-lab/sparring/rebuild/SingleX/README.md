# Single-hand X — point-first attacks and connected playback

X is a review sibling of W on port 19831. W is the direct skeleton input for all 189 standalone actions. See SingleW and SingleQ for inherited 828C provenance. The new arm performances, grip phases and connecting curves are authored here. No additional capture or external footage drives these corrections. Neither a release nor a default selection changed.

## What to play

Use linkX for playback with recovery, repetition and early queues. The next action can enter early after the last working beat. A missed input follows the return and entry clips. Use sourceX to inspect the original raw times and isolated keys. Raw clip looping in that mode resets the player, bypassing the graph. The duel uses the existing combat model and standalone clips. In linkX the W reference uses its own cuts and is fitted to the interval when longer, or held when shorter. X runs on the authored clock.

## Motion

- Reverse carry lets the point hang outward. On a reverse stab the shoulder sets the line, the wrist and point advance together, then the hand draws back. The two sides use different lanes. The forward stab has a separate grip and a shallower drive. Acrobatic and running entries can keep an initial forward grip. Hand transfer uses W's fitted five-digit tables. Inspect lanes.csv by weapon, action and striking hand. A pair of alternate strikes produces two rows per bank.
- Ordinary, jump and forward-roll sword cleaves, both with and without a shield, lead with the upper arm. The blade lags the elbow and continues below the impact plane. The lateral sweep IDs remain sweeps. Axes keep their existing attacks.
- Timing estimates rotational inertia from uniform-blade and head-weighted models in dynamics.py. Assumed masses are 0.34 kg for a dagger, 1.13 kg for a sword, 1.24 kg plus a 0.42 kg haft for an axe. These are design estimates. Braking time depends on excursion and load. A grounded exchange flexes under load, an unsupported transfer uses a gravity arc where applicable and the short wheel connections carry spin. The final trajectories are kinematic with endpoint velocity constraints, not a rigid-body simulation.
- W attack tips swept sideways during many stabs. Removing these sweeps intentionally reduces total arc, peak speed and bounding span in some clips. See clips.csv and summary.json for individual differences. Clip times and action IDs remain stable.

## Evidence and limits

- Reopened GLB channels and packed edges were tested at keys and half keys, respectively 240 and 480 samples per second. paths.csv maps 7,181 ordered full returns through shared edges and 1,952 early pairs. The 2,330 distinct connectors include 378 entry and recovery clips. The NPZ arrays follow the SingleW column layout.
- lanes.csv measures event −12 through +4 keys at 120 Hz. Feed and lateral departure use the impact blade axis in metres. Drop and across describe a vertical stroke. Minimum cosine uses each local direction. These are short contact windows, not claims of perfectly straight preparation. The motion model does not test opponent hit registration.
- seams.csv and seams-W.csv report the two cuts of every edge. Angular step is the maximum change between consecutive local rotation increments of pelvis, chest and arms in degrees per key. Root is change in pelvic velocity. Wrist and tool columns use pelvis-relative velocities in m/s. Tool uses the local positive Y endpoint, including visible shield proxies. A nonzero change can represent real acceleration.
- The signed finger test uses the handle facets and rigid finger vertices. The equipment screen uses oriented boxes. Shoe travel includes toe roll. The rotation flags in winding.csv use bone frames rather than human joint measurements. Large excursions remain in the left hand of the aerial wheel and repeated spinning attacks. Some isolated clips have higher local angular peaks. Screened proxies do not prove full mesh clearance or anatomical acceptance.
- playback.json and cycles.json record browser tests. All packed X tracks were materialized and compared with the original values. Selected actions, holds, late inputs, real repeats and duel version changes were tested live. Visual sampling in two views is partial. Production clothing, Unity and live physics performance remain unverified.
- progress.log retains the initial failed audit caused by a conflicting variable name. Subsequent readback succeeded. The final bank digests and HTTP checks are authoritative.

## Reproduction

From tools/character-room/animation-lab/sparring/rebuild in this checkout, use the existing dedicated 19383 session and the running comparison server. The installed controls are pinned. The readback commands below only regenerate evidence. SingleX/job.py check also rebuilds X and saves displaced trials. The archive requires the existing project for playback.

    python -B SingleX/job.py audit
    python -B SingleX/report.py
    python -B SingleX/inspect_x.py
    python -B SingleX/seams.py
    python -B SingleX/winding.py
    python -B SingleX/screen.py
    node SingleX/cycles.cjs
    node SingleX/play.cjs
    node SingleX/look.cjs
    python -B SingleX/verify.py

