# Combat motion comparison

The archived player remains on http://127.0.0.1:19830/ and is the owner of its two original banks. Use http://127.0.0.1:19831/compare to compare old B or old A with new A and B. Use http://127.0.0.1:19831/ for a two-actor exchange. The local links require the project service.

Use the same event to compare the silhouettes at contact or release. Use seconds to compare the actual timing at 1×. Phase normalizes different durations. Toggle skeletons with B and step with the arrow keys. The flight camera includes long throws. Hold the camera at the world origin to compare displacement.

## Choose the baseline

For the six two-handed families use the [current bank map and read-only checks](../../../../../docs/pipeline/characters/handoff-poles.md#resume). Select PF for the four independent performances with both C axes, or PC for the full C comparison. Preserve the earlier overlays and saved selections.

The A/B descriptions below cover the original family rebuild. For greatsword revisions, use the [current handoff](../../../../../docs/pipeline/characters/handoff-0101.md#resume-the-right-room). R3 and later deliberately use the 828C performance. Select an explicit revision because browser overlays can replace one weapon without changing the family manifest.

## Contents and limits

There are 40 configurations including handedness and trajectory variants and one unarmed configuration. Each GLB has six principal takes and three support takes. The keys are attack, follow, guard, block, parry, evade, idle, hit and run. The event ID and configuration are in the clip extras. An old roll ID denotes the compatibility slot. The new evade is a retreating sidestep. The old sweep slots also accept weapon-specific strikes. Transfer by actual role, never by guessing the movement from a historic alias.

The comparison body has new rest positions, bind matrices and geometry. Joint names and their parent order stay compatible with the existing 53-joint player. The lab supplies the equipment geometry and ID table. No previous baked performance is used to drive the new actors. Use GLB animations with their own scene and mesh. The spare index file comparison.csv links the six primary takes directly to the comparison player.

The source is [KayKit Character Animations 1.1](https://kaylousberg.com/game-assets/character-animations) by Kay Lousberg. See sources/kaykit.txt and sources.json for the CC0 notice and pinned origins of the input files. The source license applies to KayKit. Existing project assets retain their own terms.

A transfers rotations relative to each source T pose. It blends running into pursuit, joins draw to release, applies authored timing and travel and solves the grips, arm arcs, finger holds, props and stance for the target. The original takes are sampled by timestamp. A uses approximately 48 intervals per second. B uses nonuniform time keys. B reads the verified A binaries before changing anticipation, trunk drive, recoil, braking, stance, placement and prop trajectories. Each B row pins its A parent. direction.json records review notes and family controls for mass, turn angle and vertical displacement. mapping.json maps every project ID to the exact inputs and output track hashes.

The playback and capsule exchange tests cover these mannequin scenes only. An open hand or constant grasp can have static finger tracks. A small two-hand IK residual measures the distance to a specified grasp target, not whether the prop surface fits each finger. The head check samples rigid prop vertices relative to a proxy, with weight 0.84 along Y. It skips cords. A passing distance is not a full mesh collision result. Reprojection, full-body contacts, clothing, production characters, Unity import, game hitboxes, cancels and input buffering have not been validated here. See reference-gaps.md for source limitations.

## Repository replay

Run from the project root. The source folder is tools/character-room/animation-lab/sparring/rebuild. It requires Python with NumPy and SciPy, Node, the existing lab assets in .local/sparring-0101, project vendor scripts and the existing dedicated lab browser for inspection. Restore the archive under .local/rebuild40 to replay these banks. Start sibling.py only if port 19831 is free. Reuse the lab's existing debugging session.

Use watch.py with one stage argument at a time. seal checks the archived banks. A builds the draft. playA exercises the browser at native speed. checkA checks the draft. Review the draft and bind its manifest digest in direction.json before B. B then playB then checkB produce and verify the edited copies. test verifies the two players and exchange matrix. join measures both versions against the two archived banks, writes the coverage and comparison files and verifies all 80 packaged GLBs. Records go to progress.log. Old banks, player marks, videos and selected production models remain separate.
