# Tailor 36

Local viewer candidate only. [Tailor 35](tailor35.md) supplies the verified control. Paint Release, GLBs, clips and game assets remain unchanged. The local fitting sibling is `tailor36` on port 18378. Open `details.html` locally for comparisons. The evidence folders are `control` for original-style images, `baseline` for the original-style hand probe and `review` for the final twelve rows and served hashes.

- Amemori uses one open rolled cuff instead of split cuff facings and a separate lining tube. The drape and its motifs turn away from the hand in forearm space after the existing simulation. Check the compressed folds visually. The clearance field is an approximation.
- Roen and Yeh take strap support from clothing excluding the hood and sailor collar. Those layers follow the posed support with additional space when loaded. The hood lining and shell retain shared boundaries. Removal hides the pack straps and lets the outer layer settle closer to the clothing.
- At about 30 Hz, original walking hand or hand-accessory intersections fell from 31/34 sampled poses to 0/34. Alternate walking also measured 0/34. Running retains right wrist contacts with upper sleeve fabric or rank trim at samples 0, 1 and 23 of 24 in both styles. The original control had the same contacts at zero drape depth. Start and end repeat the cycle boundary.
- Six checks per clip and style found no strap or shoulder pad triangle crossings with the hood or collar in 48 samples. Maximum nearest section-vertex to supporting clothing distances were 3.0 mm for Roen and 4.8 mm for Yeh across five sections per side. These distances cannot exclude local clipping or bridges. Check both pack states and the remount at walk start. No held props, other clips, second LOD or Unity acceptance.

Rebuild with a fresh sibling and free port. Reuse a verified dedicated Chrome debug port in ROOM_CDP_PORT. Run the last two commands in a second shell with the same directory variable.

```powershell
$d = 'Art/_incoming/astraArt18/fitting/tailor36-replay'
python -B tools/acg-character/stage_tailor36.py --stage $d --port 18379
python -B tools/acg-character/stage_astra22.py serve $d
$env:OUT = 'review'
node "$d/audit.cjs" detail amemori_sumiha roen yeh_chengxi
```
