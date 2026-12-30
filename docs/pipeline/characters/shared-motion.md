# Shared motion on the three fitted protagonists

[Roen](http://127.0.0.1:19857/character-skill-demo.html?character=chr_protagonist_roen&version=local:chr_protagonist_roen:astra_fit) · [Yeh](http://127.0.0.1:19857/character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit) · [Amemori](http://127.0.0.1:19857/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit) · [Build receipt](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/motion.json)

Use this local sibling for cross-role skeletal edits. Keep the selected [828C Release](release828.md), [63c Release](fit63.md), [1230 fitting control](duo1230.md), saved actions and adoption pointers intact. The three preview models use the 1230 fitting room with a shared motion source. The original 828C player owns Amemori's equipped overlays, timing and combat repeat behavior.

## Edit and synchronize

1. Change [shared_motion.json](../../../tools/acg-character/shared_motion.json). Use `shared` for an action change inherited by all three. Use `by_profile` to scale an action curve by a body parameter difference. Use `roles.roen`, `roles.yeh_chengxi` or `roles.amemori_sumiha` for a local adjustment after inheritance. Each layer maps action ID to bone name to key rows. A row contains normalized time, X, Y and Z angles in degrees. Curves cover 0 through 1 with strictly increasing phase. The builder interpolates the angles at the original key times and postmultiplies each local rotation in lowercase xyz order. Match both endpoints for loops. Use the receipt's core names, including `Neck` before the browser renames nodes.
2. Run the build command from the project root. It regenerates the three GLBs from the pinned inputs. Reload the open preview when it finishes. Use `--serve` only when the port is stopped. Use `--live` to compare served models and player. The [tests](../../../tools/acg-character/test_shared_motion.py) exercise inheritance, role isolation, input rejection, parameter sensitivity and readback.
3. Recheck the changed action, nearby phases and an unchanged action on each affected role. The [Yeh jump correction](../../../tools/acg-character/shared_motion.json) is a working example. Removing a local correction restores inheritance on the next build.

```powershell
python -B tools/acg-character/shared_motion_room.py --build
python -B tools/acg-character/shared_motion_room.py --live
python -B tools/acg-character/test_shared_motion.py -v
```

For example, this value of `shared` adds a small head turn halfway through idle. The example is inactive.

```json
{
  "chr_idle": {
    "Head": [[0, 0, 0, 0], [0.5, 0, 5, 0], [1, 0, 0, 0]]
  }
}
```

For a parameter-driven adjustment on any of the 158 actions, use the same action map inside `by_profile.height_cm`, `by_profile.gender`, `by_profile.weight` or `by_profile.muscle`. The builder applies these fields in that order between the shared and local layers. Gains are the signed difference from Amemori in cm or normalized slider units. For example, an end key of 0.5 degrees around Z per cm on an arm would add 4.5 degrees for Roen and 1 degree for Yeh with the current heights. These optional curves start empty.

## Source and scope

The [builder](../../../tools/acg-character/shared_motion_room.py) reads the 53 core joint names from the 428 rig receipt and the 158 common action IDs from the 1230 models. All 19,321 native sample times per role come from Amemori 828C. The [retargeter](../../../tools/acg-character/shared_motion.py) checks the 276-joint hierarchy and local bind axes. It keeps target segment lengths and transfers translation relative to inverse-bind origins. The 54 full clips retain the target's local secondary tracks on matching time grids. The other 104 follow the donor's core-only channels. Old helper animations on different clocks are excluded. The remaining 828C variants and player-specific props are outside this build.

Use [design inputs](../../../tools/acg-character/specs/README.md) for physical targets and normalized sliders. For motion, use [actual fitted measurements](body-profile-1229.md#source-and-dimensions) and [shoe contact](shared-support.md). Keep gait gains independent from mesh dimensions. The original 19857 ankle and toe proxy is a historical control only.

## Verification

The maximum difference from the donor's lower ankle/toe proxy across four gaits was 0.475 mm on Roen and 0.168 mm on Yeh. This measures joint height only. Shoe contact, horizontal slip, clothing and equipment contact, grip, continuous performance, visual approval and Unity remain open.

- [Initial full-skin samples](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/review1/progress.log) covered idle, walk, run, jump, small pet, pickup, forage and talk gesture. The screen excludes local folds and same-region contact. Yeh's right hand crossed the right thigh at phase 0.25. A [30 Hz check](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/jump2/progress.log) exposed left hand contact at 7/30 after the right-side change.
- [Final jump check](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/jump3/progress.log) sampled both recipients at 60 Hz from 0 through 59/60. Zero sampled crossings outside local folds. Only Yeh's two upper-arm curves changed. Roen and Amemori GLB hashes stayed identical. [Front](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/jump3/yeh_chengxi-chr_jump-0.2500-full.jpg) and [profile](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/jump3/yeh_chengxi-chr_jump-0.2500-profile.jpg) use a fixed actor frame. Earlier review cameras follow the chest or hips and can rotate with the pose.
- [Live controls](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/live3/progress.log) exercised idle → walk → run → jump → pickup → walk → small pet → idle, then body and dressed mode on all three roles. The test sampled advancing frames. Sustained speed and all transitions were not measured. Recheck with held objects and a full dressed contact pass before adoption.

## December 29 acceptance

[Independent checks and paired results](../../../Art/_incoming/astraArt18/fitting/shared-motion-828/acceptance/README.md) passed shared edits and preserved local curves. Hold release approval. Across 342 original-outfit samples on Roen and Yeh, the five tested actions had no confirmed body crossings outside local folds. Recheck Roen's hand at the crouching harness. The mounted tread on Yeh's walk reached 51.15 mm below model zero at tick 11, compared with 46.63 mm in the 1230 control GLB. Check shoe surfaces before tuning ankle targets. The shared sibling missed 30 FPS on all three dressed running trials. Investigate fit cost separately from source animation and the selected 828C player.
