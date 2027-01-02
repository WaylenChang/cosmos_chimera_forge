# Pole weapon motion study E

This local comparison sibling targets the four requested 828C weapon sets. The two axes keep their C sets. Greatsword R10, earlier A through D banks, fitting assets, manual film decisions and adoption pointers remain separate.

## How to inspect

Open [spear](http://127.0.0.1:19831/compare?weapon=spear_2h&view=sourceE&role=atk_front&rig=1&rate=0.5), [banner](http://127.0.0.1:19831/compare?weapon=banner_2h&view=sourceE&role=atk_dash&film=refn53&sync=event&rate=0.5), [staff](http://127.0.0.1:19831/compare?weapon=staff_2h&view=sourceE&role=atk_rise&rig=1&rate=0.5), [scythe](http://127.0.0.1:19831/compare?weapon=scythe&view=sourceE&role=atk_reap&rig=1&rate=0.5) or the [duel](http://127.0.0.1:19831/?weapon=staff_2h&opponent=scythe&version=PE). The sourceE view shows D alongside E. The craft view compares the playable draft against the equipped pass. The linkE view compares the two completed banks during queued actions. A missed window uses the original recovery contract.

The input skeleton panel shows resampled hip-relative points in the target proportions before the prop constraints and support pass. The skeleton includes mixed layers, the source entry branch, estimated elbow influence and performance edits. It does not represent the untouched donor file. Each take stores its file digest, clock, mirrored side, contributing channels and any film observation windows. See sources.csv and the GLB animation extras. Some actions share sources with different entries, timing, aiming, footwork, mirroring and weapon constraints. A row does not imply a newly captured dedicated actor for every ID.

## Inputs and limitations

- Local verified 67-node [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app) clips use the [CC0 dedication](https://github.com/Mesh2Motion/mesh2motion-app/blob/main/LICENSE-CC0.MD). The import checks the embedded animation, joint names, track data and file digest. The candidate named for a scythe with embedded Golf_Drive is excluded.
- Spear_Thrust supplies the body of straight attacks. The rear hand drives from the butt while the opposite hand slides, releases on marked strikes and catches on the way back. Banner carry, axial roll, leverage, release timing and streamer clearance differ. A polearm run and short rotating staff takes supply the entry and transverse actions.
- The staff combines staff work and footwork with a boxing jab, punch and casting performance. The free palm and implement drive separate parts of the tide effect. The scythe uses a staff arc, a side dodge layer and a designed inner-edge pull. Its ember trail follows the returning blade. Effects are rendered in the local players.
- Existing local reference clips were reconstructed with RTMW3D-x on normal and mirrored frames. Only the supported shoulder, elbow and wrist intervals in poles_e_sources.py enter the retarget. refn53 supplies the end of a spear rush, nio18 the sweep load, nio19 the overhead phase and refn65 the descending hands after the switchglaive turn. Depth and in-between samples are estimates. The weapon axis, palms, fingers, planted feet and occluded parts are solved separately. The event-sync viewer holds the nearest sampled pose outside the captured interval. Existing user trims override this clock. The local video survey and films stay outside the package.
- nio17 has an obscured hand during the thrust. soloStaff and takeSweep show timing and spell intent. e36 loses the feet. They remain references. No dedicated performance was found for the banner fabric, a full scythe hook or a staff palm seal in the available motion library. Stop extending a single-camera estimate when the hands cross, effects obscure the performer or the feet leave frame.

## Missing performance requests

Record an original adult virtual performer in neutral training clothes at 60 fps, full body with visible fingers, both soles and the entire prop, continuous fixed three-quarter view plus a simultaneous orthogonal view. Use a floor grid, even lighting, no particles, no opponents and no camera movement. Keep two seconds of stillness at each end. Export body and hand rotations, a separate rigid prop with working-edge markers and contact times.

1. Perform a long spear rush from a low guard. Show the plant, rear grip one palm from the butt, guide sliding back along the shaft, brief release during full extension and catch before retreat. Repeat with a weighted banner. Let the trailing edge clear the fingers as the shaft redirects into a half turn.
2. Start in a low monk stance with a light staff. Transfer weight, drive an upward check with the rear hand, open the lead palm with an outward forearm rotation, close on the shaft and continue into an opposite sweep. Record a second take ending in a controlled recovery.
3. Carry a curved scythe across the shoulders in a lateral roll. Lift before turning and land before folding the knees. Open the hook outside the target line, rotate the inner edge toward the performer and pull through the hip while stepping offline. Record one continuation into a dash and one uninterrupted recovery. Keep the blade visible on the descending hand phase that follows the spin.

## Reproduction

Run python -B on poles_e_job.py with self-test, extract, A, B and audit in that order in the existing project environment. Use the original supervised launch and 19831 lab. The script uses local motion caches and the installed pose environment. Keep the frozen draft before running B. D contributes metadata, hit and queue windows, timing and hand-release categories. Neither D nor sword rotations are imported as performance. Bank hashes are checked against both the service and the retained artifacts. The first draft and equipped pass are parallel builds from the same source maps.

Use the existing test browser with poles_e_play.cjs sourceA, poles_e_play.cjs sourceE, poles_e_film.cjs, poles_e_test.cjs, poles_e_solo.cjs, poles_e_controls.cjs, poles_e_fx.cjs, poles_e_focus.cjs and poles_e_compat.cjs. Run poles_e_report.py after those receipts and the geometry audits exist. The zip is an incremental project review package and depends on the local lab and source library. Results apply to the review mannequin. Refer to report.md for unresolved contact, direction, grip and support findings.

