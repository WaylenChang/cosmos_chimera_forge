# Amemori mining sleeve 155

For the all-action solver, use [shared cloth](shared-cloth.md). This document describes its mining reference.

[Mining room](http://127.0.0.1:18956/character-skill-demo.html?character=chr_protagonist_amemori_sumiha&version=local:chr_protagonist_amemori_sumiha:astra_fit&gait=mine_pick) · [Matched views](../../../Art/_incoming/astraArt18/fitting/rain82drape155/review.html) · [154 control](drape154.md)

Local mining candidate, pending visual approval. The user considered 154 close but still saw outward tips. Keep both sleeves soft, locally flexible and full length with their original thickness. Inspect the dressed stop before declaring success. Iterate without asking the user to rediscover visible failures. Only sleeve against arm contact is in scope. Preserve Release and other actions.

## Resume

Run from the repository root with Python 3.11+, NumPy and Node. Use ordinary Python with assertions enabled.

- `python -B tools/acg-character/resume_drape155.py` verifies pinned 154 and 155 rooms, mounts, probes, captures and metrics. Add `--live` before edits to compare both served 155 files. Add `--history` for the 152 source and 153–154 checks. Stored evidence and file identity cannot establish live throughput.
- If port 18956 is free, `--serve` serves verified files without staging. Builders overwrite fixed destinations even with `--serve`. Preserve the archived rooms and create a new sibling for changes. Recover matching backups on drift. Never refresh pins to bypass a mismatch.
- `python -B tools/acg-character/test_resume_drape155.py` rebuilds 153–155 from 152 in temporary storage and checks failure handling. Preserve the ignored `Art/_incoming/astraArt18/fitting/rain82drape152` through `rain82drape155` rooms, shared player dependencies, props and `hang61fit63c`. The rebuild test cannot recover captures.
- For new evidence run `python -B tools/acg-character/resume_drape155.py --capture replay01 --cdp PORT` with an unused lowercase stem and the verified port of an existing dedicated Chrome session. The command serializes hold, stroke and arm probes, verifies all three and creates a matched gallery in the hold folder. Never launch Chrome per retry. Keep failed batches for diagnosis.
- To verify an existing batch use `python -B tools/acg-character/check_drape155.py replay01`. To create a missing gallery once use `resume_drape155.py --views replay01`. For the archive use stem `settle`. It maps to `settle`, `cycleSlip` and `armsSettle`. Fresh stems use matching cycle and arms suffixes. Clear inherited probe flags on manual runs. FAST omits arm checks.

The [handoff replay](../../../Art/_incoming/astraArt18/fitting/rain82drape155/handoff155/matched.html) reproduced all three numerical histories. Four of 150 hold images differed slightly at steps 24, 45 and 60. Compare decoded views and geometry separately. The gallery pairs the 154 control with the fresh 155 capture.

## Visual decision

Compare the 35-step strike with the same approach held at step 18 for another 42 steps at 30 Hz. Verify arm and hand world matrices, then inspect impact, recoil, rest and normal recovery. Use fixed front, both sides, back and obliques plus isolated openings and profiles. The [review skill](../../../.agents/skills/gravity-drape-review/SKILL.md#impact-and-settling) defines the reusable checks.

- [153](drape153.md) recovered length. [154](drape154.md) restored continuous bending. Keep their solutions together. The rigid post-rotation in `plumb` stretched one wall by about 4.5 mm. `damped` failed from a helper using out-of-scope wall references. Only the corrected full captures support 155.
- [tip155.js](../../../tools/acg-character/tip155.js) estimates lean at 80, 110 and 140 mm using the midpoint between the mouth and lower seam. Apply a bounded turn inside the shared length balance. Fade at speed and smooth over 110 ms. The reconstructed surface can slide while the simulated support stays fixed. Keep gravity, solver history and arm clearance unchanged.
- Validate at independent heights of 90, 120 and 150 mm. At 120 mm the right/left horizontal distances to vertical fell from 14.62/17.11 to 1.30/1.79 mm. Signed lateral offsets ended 0.13/0.79 mm inward. The tip still swings. Its peak distance from rest rose from 42 to 46 mm.
- Binding length error stayed within 1.65 mm and sampled gap changes below 0.001 mm. Settled mean absolute longitudinal error across the outer half increased from 3.25 to 3.86 mm, peak from 8.50 to 8.70 mm. Panel area changes stayed within 1%. No new upturn samples. The 39 near-body samples remain. No sampled sleeve or binding hits against hidden upper or lower arm skin. Continuous collision, other contacts, transitions, export and adoption remain unverified.
