# Human operation and tool dynamics

## Before solving

For every clip, tool, hand and character, trace Drive `characters/_motion_sources/humanoid_motion_library/game_actions.md` to the actual BVH, hand-keyed segments and exported tracks. Find real operation or measured trials for that tool. Record URL, time range or figure, side, viewpoint, grip zones, load and visible joints. Mark direct evidence, adaptations, inferred values and unknowns. A clip name, paper abstract or wrist track alone cannot establish individual finger motion.

Synchronize preparation, grip, acceleration, impact or release, braking and recovery. Track shoulder, elbow, forearm roll, wrist flexion and deviation, thumb opposition, each finger joint, both tool ends, center of mass and contact. Preserve bone lengths. Re-solve both arms when a station changes. Allow sliding only when supported by the task. Inspect thumb-base skin weights, especially on Roen.

## Geometry and load

- Measure the shaft at each grip station in its local coordinates. Separate collars, taper, end caps and guard. Interpolate pose by local cross section and hand roll. A polygonal handle changes contact as it turns. Verify palm clearance and finger-pad support on actual deformed faces across the swing.
- Record grip zone, closest surface gap, signed penetration depth, extent, slip and timing per digit. Use face intersections and containment alongside vertex-face and edge-edge distances. Sparse thumb vertices can overstate gaps. An unsigned zero can hide deep penetration. Supporting and pinching fingers have different jobs.
- Obtain mass in kg, center in m, inertia in kg m^2, friction, supports and contact duration. For unknowns bracket explicitly hypothetical light and heavy cases. Compare unloaded, loaded and contact phases. Estimate required non-gravity force at the center with m(a-g) and torque with I times angular acceleration plus angular velocity cross angular momentum. Use one frame and consistent time steps. Document geometry, density distribution and frame assumptions.
- Separate hand forces from external contact, water, string tension and supports. Opposing contact impulses require an actual contact interval. Avoid fake impacts on misses. Net force alone cannot resolve two hand loads. A shell estimate or replay at two masses gives a sensitivity check, never measured force. Check spikes against timestamps, resets, visibility and joint flips.
- Compare normal-speed multi-angle playback with the human reference. Check grasp, contact, finger release, trajectory, weight shift, recovery and interruptions. Record missing physical or visual evidence as pending. Apply [collision rules](motion-source-coverage.md#held-objects-and-transitions) and [motion checks](quality-gate.md#motion-checks).

## Reference map

Use these as starting points. Verify the exact trial or footage and record time codes before using it as evidence.

| Task | Reference and boundary |
|---|---|
| One-handed blade, dagger, dual wield, shield | [Foil handle EMG](https://pubmed.ncbi.nlm.nih.gov/19544957/) informs grip differences. [Dual practice](https://www.youtube.com/watch?v=PKISUXuS0_I) is a footage lead. [Sword and buckler](https://shop.royalarmouries.org/blogs/news/introducing-the-i-33-sword) illustrates configurations only. Verify separate arm paths, straps and recoil with live examples. |
| Greatsword | Compare bilateral pressure timing in [kendo](https://pmc.ncbi.nlm.nih.gov/articles/PMC9921416/). Recalibrate for the actual mass and balance. |
| Spear, staff, banner, scythe | [Spear study](https://www.physactiv.eu/index.php/par/article/view/121), [wushu definitions](https://wfa-asia.org/en/uploads/ueditor/file/20250801/1754021568791730.pdf#page=118) and [mowing footage](https://www.youtube.com/watch?v=1ReB-4quchc). Verify guiding hand, drive, sliding, off-axis blade and flag drag separately. |
| Axe, hammer, pickaxe | [Simulated hammering](https://pmc.ncbi.nlm.nih.gov/articles/PMC2901240/), [axe manual](https://www.pcta.org/wp-content/uploads/2020/12/USFS-Ax-Manual-2020.pdf#page=138), CMU 79_04 and 79_01. Compare windup, head-heavy swing, hit, miss and rebound. Use both hands on one shaft for chr_mine_pick. |
| Rod and net | [Casting sequence](https://www.flycastinginstitute.com/researchfiles/okeefe_isb2005.pdf) and CMU 79_34, 79_35, 80_12. Separate rod bend, release, wait and reel. Test net drag and lift independently. |
| Knife, pan and ladle | [Pinch grip](https://eatwell.uky.edu/sites/default/files/2024-05/knife-skills-4.pdf#page=4) and [wok motion](https://pmc.ncbi.nlm.nih.gov/articles/PMC7061713/). Verify board contact, rim pivot, contents and liquid separately. Shared cooking clips need distinct paths. |
| Tongs, wand, boomerang | [Digit-load coupling](https://pubmed.ncbi.nlm.nih.gov/32232541/), [tongs footage lead](https://www.youtube.com/watch?v=CH980wjMyaM), [boomerang notes](https://www.usba.org/wp-content/uploads/2026/10/MHR-056.pdf#page=11). Separate squeeze, lift and release from hammer impact. Verify short-stick analogues, spin, flight and catch independently. State missing workpieces and surrogate differences. |
