# Astra 40b failure guide

Use the [current measurements and commands](static-fitting.md#open-replays) for the recorded fitting copies. The values below describe experiments on these meshes.

## Separate geometry from animation

- The user still saw a long bare neck after the first edge ratios improved. Measure chin height above the shoulder surface and the joint line separately. Use identical cameras, times, scale and landmarks. A rigidly misplaced head can have perfect edge lengths. A turn changes the chin trajectory. Hidden endpoints extend inside clothing and the skull.
- Trace the actual visibility branch in `character-viewer.js`. Full dress uses separate neck and finger pieces. Removing an item can select the continuous surface with an index mask. A full-skin cloth probe tests hidden geometry and cannot substitute for a dressed close-up.
- Compare global rest centers, parent transforms, animation channels and inverse binds. The torso-to-head tracks here rotate. A difference in donor stature alone does not explain a visible stretch. Keep facial rings, morph targets, hair, eyes, hats, earrings and frames aligned. Recheck topology, normals and both profiles.
- Fit the uncovered body first. The original high collar and headphones masked the long neck. Preserve the face design and natural pose. Roen needed a lower head and fuller trapezius. A shared lateral gradient pulled the shoulder into head rotation. Separating chest-to-neck from jaw rotation reduced that artifact. Check the exposed shoulder and upper back even when the face looks correct.

## Trace the deformation

- The 122-joint Profile, the 276-joint 40b donor, the fitted export and the room overlays have different capabilities. Verify the actual donor hash, action IDs, parent order and mounted revision. Preserve donor helper timing. The former ten Roen overrides change both timing and motion. Comparisons across that switch cannot isolate a skinning effect.
- Use unsigned 16-bit joint indices for this donor. Trim padded renderer matrices before saving. A hard fourth-weight cutoff created shoulder spikes near 7–10× when adjacent vertices differed by a tiny neck influence. Reserve space for the neck and fade the shoulder contribution smoothly. A narrower neck mask improved the shoulder while worsening most neck clips.
- All 30 finger bones had animated channels while zero influenced the original fitted meshes. Inspect both skin representations and numbered meshes. Place each chain from recipient palm and fingertip centers. Check forward offsets, thumb opposition, proximal webbing, nails, glove trim and open finger ends. Preserve the wrist blend. A hard switch to hand-only weights created a seam. Splitting the web by nearest finger produced extreme strain. Evaluate both adjacent chains at their own phalanx stations and blend only through shared tissue.
- Track fingertip displacement in palm coordinates with props off. Inspect the active and opposite hands during release, direct seek, rewind and interruption. Avoid applying full clip curl on top of a bind-space grip. Restore raw transforms before each mixer update, including unchanged tracks. The room restoration map stores a quaternion and position per bone. An incorrect tuple unpack caused repeated exceptions despite a successful process exit. Fail on browser exceptions.
- Check the complete inventory. Ancestors, sockets and unweighted helpers serve different purposes. Some unweighted matrices drive viewer corrections. Never assign a donor-specific garment bone merely to increase coverage.

## Fit and replay

- An upper-chest-only headset crossed the chin in deep block. A neck-only trial increased jersey crossings. A uniform neck and chest blend kept the parts together. Check for residual deformation under large rotations. Apply one blend to the whole assembly. Keep the hood on the torso. Lowering the entire hood increased pack interference. Recess the rear lip and route the front around the strap. Test block, roll, run, pet and standing views together.
- Check both styles, individual removals, exposed seams and underlying skin. Count sampled cloth-to-skin and layer crossings separately. Confirm apparent regressions on actual triangles and images. Topology changes alter sampled edges. A lower global count can hide a new recurring pair.
- Finish each producer before reading its outputs. Reading a partial pose buffer caused a reshape failure. Mixing a new export with old owners or cloth results caused valid drift failures. Keep controls immutable, use separate run directories and record hashes before and after capture. Post-run hashes alone cannot prove capture-time identity.
