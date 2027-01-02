# Single-hand AF · paired motion review

Open index.html in .local/rebuild40/SingleAF with the existing local server on 19831 running. The left side is AD and the right side is AF. The first group of ground links plays each full clip at half speed. Only the attack window leaves a trail. The endpoint can finish higher or lower than it started. The traces remain visible during recovery. The control to hide the trail is unchanged.

## Scope and inputs

AF is a mannequin review sibling of AD. The source action IDs, hand assignments, rig, events, contact timing, controls and clip lengths come from the project's AD GLBs. The parent digest is in each new asset. Solo actions outside the four dual aerial entries and five ground turns retain AD animation data. The mounted sword, dagger, dual blades, sword with shield and axe with shield were resolved by prop key. The dagger bank name also mentions a wand. No ranged, thrown or two-handed action was used.

The new poses are authored by rig curves on AD. The aerial pass adapts the limb choreography from AE. Estimated segment masses and two 340 g weapons drive a numerical fit on the repeating phase. See inertia.py, wheel_af.py, level.py and SingleAD/README.md. Earlier visual studies of skating and launch are reference only. No recording, motion capture, extracted game animation, licensed external skeletal track or new video was used for AF. Historical coverage and input notes are in SingleQ/catalog.csv and SingleQ/inputs.json. No external footage is bundled or licensed by this review.

## Aerial movement

- The pushing leg stays open through the counter-swing. The pose begins collecting after key 49. The first complete roll uses keys 68–132. The repeating pass covers 64 intervals at 120 Hz and advances 0.9 m. The finish opens the body toward the original landing. First contact is at key 50 and the lowest estimated center follows at 61.
- An offset between the pelvis and chest, a small independent head turn, opposing knee and elbow changes and shifting leg reach vary the silhouette throughout the turn. The chest long axis sweeps a closed cone around X. Its tilt and sweep rate vary smoothly. The loop retains the large knee and elbow excursions of AE, spreads the timing of extension across both legs and keeps the tilt between AD and AE. The phase is deterministic to avoid a jump where repeated cycles meet. The tilt is measured relative to X. A jump is counted as banked when it first enters the 18 degree cone.
- The fit compensates for limb motion around the translating estimated mass center. It targets one component of angular momentum in the repeating phase. The chest direction is a visible proxy for the long axis. It is distinct from the instantaneous angular velocity vector. The bank, repeated airtime and braking are stylized and kinematic. No physical validation of a human performing this move is implied.
- The native release and landing times and estimated center path are retained. Grip, local joint speed, arm impulse, tip travel and shoe motion are checked separately. The faster elbow and wrist steps in some phases accommodate the larger excursion. See the action table for the paired peaks.

## Ground strike

- The entire ground take uses AD as its starting pose. Only shoulder, arm and hand yaw changes. The off hand in the dual bank has a larger deficit than the lead. Allow its shoulder to open earlier, let the elbow and grip carry the arc and compensate at the palm. The sword, axe and dagger banks each get a different pair of lead and exit angles. Retain the original high and low lines, pitch, leg work, waist turn, head and hit times. The level field names the horizontal yaw measurement window in the viewer.
- The measurement starts 20 keys before contact and ends 48 keys after. Use these same 68 intervals for both versions. No windup or follow-through contributes to the result. All corresponding early queue windows were checked for truncation. A complete angular orbit can have different start and end radii and heights.
- posture.py compares the exported clips against AD across the entire take. pose-control.csv records height at native keys and midpoints plus pitch, grip, elbow and torso errors. balance-control.csv places AF between AD and AE using the chest axis and separately checks the four joint excursions and estimated mass path. The axis is steadier while the joints stay active. Neither clip uses per-frame noise.
- Measure signed, unwrapped XZ angles of each tip and hilt around the moving pelvis, and of the projected weapon axis. Independently repeat the tip measurement about the fixed midpoint of its XZ bounds. A return or stall fails the test. The tip is the mesh extent on the weapon's positive local Y axis. The axe measurement is a single distal point. Full-action arc and speed are tested separately.
- level.csv contains totals and speed. horizontal.csv contains each 240 Hz sample. The sourceAF links with cut=1 and trail=1 draw each weapon from the GLB interpolants. Dual trajectories are separate segments. The same clock is applied to AD.

## Reproducibility and limits

From tools/character-room/animation-lab/sparring/rebuild, SingleAF/job.py check runs supervised build and readback. Retain previous builds and control snapshots. The original test instance on port 19383 is shared. The stage-specific commands used for evidence are listed below.

1. Run ledger.py, seams.py, transfer.py, inertia.py, proof.py, inspect_af.py, stroke_test.py, detail.py, deltas.py, continuous.py, posture.py and balance_af.py in SingleAF with Python -B.
2. Use install.py only with the pinned controls. Run look.cjs, play.cjs, switch.cjs, cycles.cjs, live_af.cjs, air.cjs and cut.cjs with Node. These include selected real-time paths, reloads and a duel. They leave player saves and existing tabs alone.
3. Run report.py followed by verify.py. The final pack.py uses exclusive creation and reopens the archive to compare every file with its input. The source project and local server remain dependencies.

Each solo take and connection is measured at native keys and midpoints, including 480 Hz hand changes. Edge movement is also compared on a common 240 Hz grid. The shoe metric accumulates near-floor travel below 12 mm and includes toe roll. The bridge ledger includes early and missed inputs. Path enumeration and numeric readback cover more cases than browser playback. The images are selected frames. Grasp and crossing checks use the review geometry and contact proxies. Small local overlaps, weapon clearance against dressed characters, exact force, opponent response, engine integration, sustained performance and production approval remain unverified. No adoption pointer was changed.

## Observed limits

The dual secondary blade needed the largest change in azimuth. Its speed at the primary contact frame rises about 55 percent against AD as it covers more angle in the same time. Its own path has no extra hit marker. The combined aerial attack into left dash retains one 14.19 mm hand impulse with aligned velocity before and after braking. See impulses.csv. The signed yaw tests are independent of endpoint height and blade inclination. The synchronized loop links play both clips on one clock. Queued views can show different local times when one side is inside a connector.
