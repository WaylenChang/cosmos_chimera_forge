# Greatsword R6

[Compare all actions](http://127.0.0.1:19831/compare?weapon=sword_2h&view=library&role=atk_sweep_r) · [Sparring](http://127.0.0.1:19831/?weapon=sword_2h&version=R6)

The action selector and combo catalog of 828C agree on 40 greatsword IDs. The 14 movement and posture slots include the left roll under the base roll name. The 19 attack slots include a complete whirlwind and its three phases. Three defense, two reaction and two legacy takes complete the set. Draw, stow and general player state changes are outside that catalog.

The left panel transfers the captured 828C world rotations to the comparison body. Proportions differ from the dressed original. The right panel uses a single sword, the R5 right sweep and matching idle, plus the reworked 828C tracks. A 120 Hz solve carries the weapon from both shoulders, follows the leading edge, adjusts forearm swivel and closes fingers around the handle. Defense uses an open left palm behind the blade flat. The ground carry follows the tip. A sampled strike marker describes a forward pass for review. A multi-turn animation requires the game to resolve every active damage window separately.

The exported greatsword-R6.glb has the public animation names. The browser variant uses nine short slot names for the original sparring controller and keeps public IDs in extras. Only animation names differ. The CSV links every take to the running comparison service. Press K to jump to the sampled strike. The arrow keys step a source frame of the right panel. I and O set a temporary loop. Choose the hilt camera for fingers or the hand camera for arm posture.

## Integration

Use the included bind and mesh on the 53-joint mannequin. Time is in seconds. Units are metres, Y up, Z forward. Read the movement origin and source offsets in r6-branches.json before entering a dash, jumping strike, roll attack or rising cut. The two rises use a translated low stance. Offset the moving actor once. A repeated whirlwind joins start, loop and finish at the common pose. Keep attack recovery separate from loop playback. Scrubber wrap alone is not an authored return or proof of cancellation safety.

## Verification

Run from the project root with the existing 19829 source room, 19831 comparison room and dedicated lab browser. Use tools/character-room/animation-lab/sparring/rebuild. Capture with node capture6.cjs, then run python armed6.py. Run python watch.py greatsword6 for dense weapon checks, python armed6_limbs.py --dense for nonadjacent limb pairs and node armed6_test.cjs for playback and node armed6_sheet.cjs for the pose preview before python armed6_pack.py. For a full supervised build after capture, use python watch.py deliver6. The watcher logs to .local/rebuild40/progress.log.

The readback tests reconstruct local rotations and translations on the GLB grid and its midpoints. The weapon check includes forearms, body, legs, blade and guard. Hand contact on the handle is intentional. The left-hand defense metric measures the authored palm station. Flat clearance uses a local thickness estimate. The limb check excludes adjacent joints and the normal shoulder fold. Check each report for residual intersections. These are discrete checks on the lab mesh. They do not certify finger pressure, collision-free runtime blends, continuous cloth or character contact, combat timing in Unity or production adoption.

