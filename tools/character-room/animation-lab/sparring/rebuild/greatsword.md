# Greatsword R2

Open [comparison](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack) or [sparring](http://127.0.0.1:19831/?weapon=sword_2h&version=B). The local URLs require sibling.py. The first column defaults to the previous B. The current version is a comparison candidate on the same 53-joint lab mannequin. No game character or production release changed.

## Scope

The project ID is chr_atk_sword_2h_sweep_r. The take inside each GLB is attack. Use the paired idle in the same file to start and finish with both hands clear of the guard. Seven other takes, including the separate pursuit strike, retain their previous animation tracks. Those takes do not inherit the collision result for this attack.

The underlying source is KayKit Character Animations 1.1 by Kay Lousberg. The source GLB and CC0 notice are in sources. The project sword and the mannequin retain their own terms. Method A mirrors Melee_2H_Attack_Slice with its arm, shoulder, hip and support motion. It maps the two moving hand slots to a common grip frame, fitted to the available handle length and the new arm proportions. The clip contains the original source frame at each playback key. The blade edge follows the transverse travel at impact. The original 24 Hz donor has different proportions from the target. This is an adapted movement.

B starts from the reloaded and checked A. The local refn58 study supplied the low hold, short transfer and sustained follow-through. The interval around 0.8–2.8 seconds has a partially occluded fast cut. Hand depth, blade angle and time remapping are authored. It is not a video reconstruction. B shifts the pelvis ahead of the upper torso, raises the load and carries the hands out through the follow-through. Both clips brake before returning to the same two-hand grip.

## Evidence and reproduction

Review review.jpg for matched poses on the previous and revised versions. A.jpg and B.jpg show the current versions from three cameras. The validation reports measure the active GLB at every key and three more instants per interval. They separate the intended contact between the hands and grip from hand contact with the guard or blade and from contact of the weapon with the remaining skin. They also check opposite arm and forearm to trunk intersections. They do not certify continuous collision freedom, finger pressure, other outfits or Unity. The sparring harness uses target capsules, with independent hit timing and hitstop.

From the project root, set the script directory to tools/character-room/animation-lab/sparring/rebuild. Use the existing project lab server, data and dedicated browser. Run sweep2.py, sweep_play.cjs A and watch.py sweepA. Inspect the A contact sheet and verify its pinned digest before running sweep_refine.py, sweep_play.cjs B and watch.py sweepB. Run watch.py sweepUI to exercise the published comparison and two-actor player. The original control GLBs and their manifests stay in place. Their legacy validation links remain labelled separately in the UI.


## Project comparison

Open [828C and R2 B at original speed](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=r2) or [overhead paths](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=r2&preset=top&trail=1). The R2 selector loads oldA and B, using the R2 file for the greatsword. The R2 pair uses B for the optional reference panel. Event sync maps each clip's own marker to 54% and changes the playback rate. Choose seconds for a timing comparison.

Run compare_project.py to regenerate .local/rebuild40/greatsword/project-vs-r2.json. It checks the project sample against the archived 30 Hz capture after the shared depth offset and verifies equal sword geometry. Each mannequin uses its own inverse binds and limb lengths. The report samples 505 evenly spaced poses per clip, including both endpoints. The forward crossing is the pass through world X = 0 at the greatest positive Z. This is a motion reference independent of gameplay hit detection. Run node on project_test.cjs with the existing comparison service and dedicated test browser to check both sources, timing, trace, optional media, action selection and return to three columns.

## Greatsword R3

Open [828C and R3](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=r3), [the three-way review](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=three) or [the R3 exchange](http://127.0.0.1:19831/?weapon=sword_2h&version=R3). The project view selects the latest candidate. Use view=r2 to revisit the earlier pair. The catalogue and player on the earlier origin remain unchanged.

Run sweep3.py against the original 30 Hz 828C capture and the archived B/sword_2h_r2.glb. It transfers the project motion in the bind frame to the longer-armed 53-joint mannequin, with a widened swing-foot path around the support boot. The moving hand centre, shaft yaw and pitch come from 828C. Use the two R2 grip stations, adjust wrist roll and solve both elbows before aligning the blade to its transverse motion through the cut. The new low ready pose matches both ends. The seven other animation tracks are inherited. Only the sparring player constrains the transition to the existing follow-up grip.

The output is .local/rebuild40/B/sword_2h_r3.glb. Run sweep3_check.py, node sweep_play.cjs R3, node project_test.cjs and node sweep_test.cjs with the original 19831 server and shared browser. The report in .local/rebuild40/greatsword/r3-validation.json covers keys and three intermediate poses per interval. It separates the hands on the handle from the blade, guard, forearms and opposite limbs. The exchange grip check covers the attack and the blend into and out of pursuit. The pursuit clip itself is inherited. These checks are limited to the lab rig and specified triangle pairs.


## Greatsword R4

Use [R3 and R4](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=coordination), [828C, R3 and R4](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=sequence) or [R4 sparring](http://127.0.0.1:19831/?weapon=sword_2h&version=R4). The r4 selector compares 828C with R4. The r3 selector keeps the previous pair.

Run sweep4.py and sweep4_check.py in order. The generator verifies R3 against the original 828C capture and reuses its timing. The turn starts over the supporting ankle. The lead foot plants as the torso transfers weight. The hilt is solved with both shoulders, the edge frame determines the wrist targets, and the elbow plane and palm roll guide both arm segments. The new pose at both ends also supplies the equipped idle. Seven inherited clips remain unchanged. The existing follow-up transition applies only in the sparring player.

Run node sweep_play.cjs R4, node project_test.cjs and node sweep_test.cjs with the original browser and server. Inspect .local/rebuild40/greatsword/r4-validation.json and player.json. The comparison uses yaw speed peaks within the cut window, plus ankle displacement over the pivot and planted phases. Ankle displacement excludes sole rotation. Distal upper-arm contacts exclude the shoulder fold. Results apply to this lab rig and the tested pairs. The release and game controller are unchanged.

## Greatsword R5 and frame review

Open [R4 and R5 at impact](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=grip&focus=hilt&frame=140&rate=0.25), [828C, R4 and R5](http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=hands) or [R5 sparring](http://127.0.0.1:19831/?weapon=sword_2h&version=R5). The project selector follows the latest candidate. The r4 selector keeps 828C with R4.

Run sweep5.py after R4 and check sweep5_check.py. Read .local/rebuild40/greatsword/r5-validation.json. The rear hand maintains constant roll around the shaft. The elbow clears the pommel and the fingers follow opposing tangents around a 12 mm radius. The paired idle and attack use a 33 mm palm offset. The sparring player blends to the inherited pursuit hold. Peak left wrist bend is higher than R4. The finger check measures distance from vertices to the handle axis. It does not verify grip pressure, continuous collisions or dressed character fit.

Use the existing server and shared automation browser for node grip_test.cjs, node sweep_play.cjs R5, node project_test.cjs and node sweep_test.cjs. The comparison timeline follows the rightmost take's key times, starting at frame 0. Space toggles play. Left and right step one key. K jumps to impact. I and O mark the interval. Escape clears the interval. L toggles looping. F toggles fullscreen. The hands camera shows both wrists in world space. The hilt camera keeps the sword fixed. The comparison interval is temporary and independent of reference video marks.
