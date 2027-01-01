---
name: character-studio-batch
description: Coordinate multi-character Blender studies, prevent duplicate assignments, audit batch quality and skill adherence, verify sealed art and fitted rigs, or recover a stopped production queue. For coordinators only.
---

# Character studio batch

Resolve the cycle in [MEMORY.md](../../../MEMORY.md). A status request, quota change or handoff authorizes no restart.

- [December 30 review](../../../docs/pipeline/characters/cast-1230.md#current-state) uses three model slots. Check the [stopped review receipts](scripts/audit_cast.py) from the repository root with `python -B .agents/skills/character-studio-batch/scripts/audit_cast.py .local/cast-1230`. It reads local evidence only. A missing cycle means status is unknown. Check workers and current provider state separately.
- [December 28 rig batch](../../../docs/pipeline/characters/studio-1228.md) has a different roster, donor and [read-only audit](scripts/audit_studio.py). Keep its closure and counts separate.

## Assign once

1. Resolve the requested roster, exclusions, priority and per-role approved sheets through the character index. Verify front, three-quarter, side and back hashes. Reserve one fresh studio per role and revision. Check existing notes, folders, receipts and surviving workers by PID and creation time. Block ambiguous ownership.
2. Under a shared lock recheck the stop condition and claim one role. Publish a short status note in the role folder with owner, start time, current stage and eventual delivery links. Keep it outside the sealed art. A duplicate receipt counts once. Conflicting receipts or active owners need investigation.
3. For authorized parallel work isolate artists by role. Send only the task and approved sheets under [independent art](../../../docs/pipeline/characters/static-fitting.md#independent-art). Keep donor files and earlier results with the coordinator. Give each worker one role. Separate the queue, watchdog and alerts from the artist.
4. Display per-worker events, role progress, latest renders, original views, errors and last update. Check disconnected and stale views, role changes and duplicate claims. Test progress and failure notification before handing off long jobs. Background CLI workers may be absent from the chat agent list.

## Initial quality and retrospective audits

- In the independent brief request visible milestones using only approved art. Establish the face and expression front first, then oblique and profile, hair volume including the rear, uncovered proportions, garment layers and complete silhouette. Retain stage views. Inspect identity and construction before decoration. Keep previous models, research recipes, measurements and donor references outside the artist context.
- Record requested expression channels and motions for each role and stage. On sealed exports inspect actual independently working controls, clip coverage, deformation and surface response. A shared blink does not satisfy separate eye controls. Count downstream rig integration separately from initial art. Keep static-only work static.
- Reconstruct the effective brief and skill text at execution time, including uncommitted revisions where evidenced. Separate availability, assignment, confirmed reads, observed execution and verified output. Treat missing logs as unknown. Match source hashes and role IDs before comparing repairs. Separate new builds, repairs, leads and unassigned roles. Limit aesthetic conclusions to inspected examples. See the [batch review](../../../docs/pipeline/characters/handoff-1231.md#batch-quality).

## Choose the delivery

For a revision, freeze the requested original before analysis. For missing art, isolate the artist and verify the seal before opening old work or a donor. Use the approved inventory path literally, including IDs already ending in `_01`. Work in role-specific local scratch when mounted writes delay sync. Keep the authoritative queue, roster and receipts outside each artist's files.

For a three-version review follow [model delivery](../character-model-delivery/SKILL.md). Preserve the analysis, authorized edits, fresh multiview comparison and optimization in that order. Only apply donor transfer if requested.

## Seal before transfer

Verify contained, distinct paths for each required model and review asset. Inspect the reopened BLEND and GLB with scripts disabled. Seal actual files before opening a donor. For the [December 28 workflow](../../../docs/pipeline/characters/studio-1228.md) keep the separate reference, front-first visual review and light initial physics pass.

Fit only a requested donor in a new build. Preserve auxiliary bones, expressions and recipient clips. Apply [retargeting checks](../blender-game-motion-extended/SKILL.md#retargeting-evidence) across switches before changing batch pointers.

## Finish or stop

- For an authorized quota-limited batch, sample the authenticated meter under the claim lock before every claim and after completion. On read failure hold new claims and preserve pending completion receipts. Use the actual quota policy. In the December 30 cycle the cap is three, one with 5% or less remaining and zero when exhausted. Drain excess occupied lanes naturally. Check the cap inside the claim as well as in the manager.
- Compare usage with the previous sample and the reset boundary with the first sample. The recorded provider clock can oscillate by one second. Repeated small forward steps must not move the baseline. A usage drop, advance beyond tolerance or expiry closes claims. Preserve the history across manager changes. Never infer a reset from context compaction or a predicted time alone.
- On a user stop after the round, record a drain under the same lock immediately. Admit no new roles. Complete verification and authorized cleanup for assigned work only. A paused cycle can have a false quota closure flag. Keep the drain sticky and show zero capacity. A monitor awaiting a never-assigned seal should exit as skipped after checking ownership and terminal state. Preserve any original alert. Missing assigned work remains an error.
- Reconcile manager, watchdog, independent preflights, child processes and terminal receipts by PID and creation time. Check no launch followed the stop marker. Reconcile the local UI, mounted copy and role receipts. Keep running review servers independent from dispatch. Report verified, waiting, in-flight, blocked and unapproved work separately.

## Recover safely

- A synchronized file can change while the producer is active. Check worker identity, logs, file freshness and seals before a bounded retry. Keep failed captures and prior receipts. A monitor error does not authorize another artist.
- On an explicitly authorized continuation, re-inventory the exact role IDs and pending phases first. Use a fresh run record with the previous evidence linked. Preserve completed roles and resume only missing stages. Reconcile changed assets, duplicated IDs, delayed writes and child exits before a new claim. Leave prior terminal records intact.
