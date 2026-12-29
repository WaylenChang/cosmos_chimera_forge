---
name: character-studio-batch
description: Coordinate multi-character Blender studies, prevent duplicate assignments, verify sealed art and fitted rigs, or recover a stopped production queue. For coordinators only.
---

# Character studio batch

For the December 28 cast use the [batch handoff](../../../docs/pipeline/characters/studio-1228.md) and its stop condition. Inspect existing work before any dispatch. A status check does not authorize a restart.

## Assign once

1. Resolve the requested roster, exclusions, priority and per-role approved sheets through the character index. Verify front, three-quarter, side and back hashes. Reserve one fresh studio per role and revision. Check existing notes, folders, receipts and surviving workers by PID and creation time. Block ambiguous ownership.
2. Under a shared lock recheck the stop condition and claim one role. Publish a short status note in the role folder with owner, start time, current stage and eventual delivery links. Keep it outside the sealed art. A duplicate receipt counts once. Conflicting receipts or active owners need investigation.
3. For authorized parallel work isolate artists by role. Send only the task and approved sheets under [independent art](../../../docs/pipeline/characters/static-fitting.md#independent-art). Keep donor files and earlier results with the coordinator. Give each worker one role. Separate the queue, watchdog and alerts from the artist.
4. Display per-worker events, role progress, latest renders, original views, errors and last update. Check disconnected and stale views, role changes and duplicate claims. Test progress and failure notification before handing off long jobs. Background CLI workers may be absent from the chat agent list.

## Seal before transfer

Inspect the front before other views at each appearance stage. For this cast generate a separate reference, reconcile the originals, then review face, hair, proportions and uncovered body, each worn garment for clearance, then each component for fidelity. Preserve the expressive cel-shaded face and body and painterly hair and clothing. Continue with facial controls, unarmed movement, hair and suspended items, cloth and performance. Keep the initial physics pass light. Record minor contact, baked motion and runtime limits.

Verify distinct, contained paths to editable BLEND, animated GLB, beauty, detail, multiview, generated reference and review. Reopen both models with scripts disabled, inspect poses, portability and facial controls, then seal the actual files. Treat a handoff declaration as a request for verification.

Fit the requested donor to each sealed recipient in a new build. Preserve auxiliary bones, skinning, expressions and character-specific clips. Apply [retargeting checks](../blender-game-motion-extended/SKILL.md#retargeting-evidence). Verify the reopened surface against the source across action switches before updating the batch pointer and index. Preserve rejected builds and the original seal. Keep game adoption separate.

## Recover safely

- A transient read error on a synchronized stage file can occur while art is progressing. Check worker identity, logs, file freshness and seals before retrying a bounded read. Preserve incident evidence. Never start another artist to resolve a monitor error.
- For a quota-reset stop, read live usage after each completion and before each claim under the same lock. Pause dispatch if unavailable. Persist closure on a usage drop, advanced reset window or expiry. Finish only roles in flight, then close. An exhausted quota can interrupt a role. Resume only its unfinished work when allowed. Never reuse an earlier clock cutoff or automatically reopen a closed queue.
- Reconcile all lanes, role notes, current model pointers and receipts with [the read-only audit](scripts/audit_studio.py). Report unique roles, outstanding work, transfer failures and technical limits separately from visual approval and remote sync.
