---
name: blender-game-motion-extended
description: Build and verify character motion, retargeting, held-object contact and interrupted game transitions.
---

# Game motion

For [fitting copies](../../../docs/pipeline/characters/static-fitting.md#integration-checks), retain the sealed art. Verify each recipient's scale, joint centers, bind pose and garment response before reusing a donor rig. Test uncovered bodies separately when available. Record missing coverage and never require reciprocal technique transfer.

1. Map exact clip IDs, intent, entry pose, contact, hit, release, cancel window and recovery. Retiming requires event updates. Follow [source coverage](../blender-anime-character/references/motion-source-coverage.md).
2. For every held item, read [human operation and loads](../blender-anime-character/references/human-tool-motion.md) and [collision and transition rules](../blender-anime-character/references/motion-source-coverage.md#held-objects-and-transitions). Check the actual task before reusing a clip. Test the most constrained pose first.
3. Classify locomotion from foot contacts. Walking needs alternating support and double support. Ordinary running needs flight, single-foot impact absorption, arm swing and appropriate lean. Compare cadence, stride, speed, slipping, weight transfer, starts and stops against character scale and human reference. Changing playback speed alone is insufficient.
4. Compare similar clips side by side. Enter from the evaluated preceding pose. Test normal completion, cancellation, repeated triggers and re-interruption. Check lingering pose or cloth weights, direction, support and object attachment. Retest after integrating shared code and per-character corrections.
5. Use [joint diagnostics](../blender-anime-character/references/human-deformation.md) for volume loss, digit synchrony, IK and rotation discontinuities. Consult [secondary motion](../blender-anime-character/references/targeted-repairs.md#secondary-motion) when transferring state between views.
6. Verify integrated playback through [room review](../character-room-review/SKILL.md).
7. Complete the [motion review](../blender-anime-character/references/quality-gate.md#motion-checks) and [character acceptance](../blender-anime-character/SKILL.md#motion-acceptance). A missing export, load reference, angle curve or playback remains pending. Preserve known violations as failures.
