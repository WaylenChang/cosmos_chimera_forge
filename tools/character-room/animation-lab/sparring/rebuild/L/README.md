# L combat review

Open [K and L at each inspected frame](../../../../../../.local/rebuild40/poles/L/index.html) or the [paused L parry](http://127.0.0.1:19831/?weapon=sword_2h&opponent=sword_2h&version=PL&policy=counter&at=contact). The original viewer and profile remain on ports 19831 and 19383. L is a review sibling of K. No adoption, new donor or change to earlier GLBs.

## Motion

The six public outputs with edited samples are the two long axe front entries, hammer left jump and left roll, greatsword parry and backward roll attack. Spear, banner, staff and scythe have identical K pose streams. No regenerated game characters or textures are included.

- Transfer twist from the rear wrist into the forearm without moving the palm. For the axe, distribute the correction between axial roll and elbow swivel. Preserve the forearm chord, local finger poses and tool path.
- Roll the hammer elbow plane at 111. Carry the handle with both hands through 95–104 and 201–205. The 207 speed peak and the 209 contact remain exact. Keep the separate jumping strike at 143–145.
- The first greatsword parry reversal at 48 occurs before contact. Blend world and moving chest fits at 42–54, then keep every pose from 55. Fit the early backward roll at 20–32. Its peak travel speed during the roll increases by 0.047 m/s. Impact, attack angle and cut tangents stay unchanged. The hammer jump elbow winding measurement changes by 0.00012 degrees or less.
- Five flags remain above 14 mm in the world-space arm third difference. They are the hammer jump at 143, sword pursuit at 128, backward roll strike at 205 and the same sword finisher at composite 511 and standalone 79. Keep them for coordinated strike and brake timing.

## Duel

The original planner decides the outcome and schedules actions. For a successful L greatsword mirror parry, the viewer tests the mounted blade triangles every half tick for up to three frames from the decision. If they intersect, hold at that pose and place the spark at the intersection. The 100 ms duration is unchanged. No fallback or miss is converted to a parry. The camera and normal game inputs remain available. Use the comparison links without a policy query for normal play.

At default and close distance, the decision at 57.6 precedes the first sampled crossing at 58.5. K freezes 7.5 ms before contact. L freezes on the crossing. With 0.45 m extra distance a glancing mesh crossing is still a gameplay miss. This is an intentional separation of the visual check and game rules. Mesh measurements sample the visible blade, not a calibrated continuous rigid-body impact. They do not certify clothing or other weapon pairings.

## Run

Use the project root for Node and this directory for Python, with the parent rebuild environment available. The detached supervisor and interruption watcher write to the local L progress log. Check that the local server is already running. The current input plan is in the review directory. Do not replay player_patch.py over later viewer edits.

1. Run the detached supervisor with `python -B -u watch_l.py banks` and then `python -B -u watch_l.py room`. The first job writes only L and checks raw streams and native and half poses. The second uses the existing Chrome session for all live receipts. The alert mechanism accepts the self-test stage.
2. Run `python -B trace_l.py` and `python -B report_l.py`. The field armD3Mm uses tick t−1 through t+2. Wrist half step and tip speed use forward 240 Hz intervals. The last speed repeats the preceding interval. The all-clips table uses native step maxima and 20-tick elbow turns. Compare slip with K using both original and current contact masks.
3. From the repository root run `node tools/character-room/animation-lab/sparring/rebuild/L/index_test.cjs`. Run `python -B check_l.py --pack` here to package. Use `python -B check_l.py` without arguments to recheck the current archive and preceding H through K layers. Historical controls are evaluated against the exact menu backups, not edited in those archives.
