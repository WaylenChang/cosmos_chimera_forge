# Amemori shared integrator 196

Separate study derived from [193](cloth193.md) using the exact 155 fitted GLB. No release change.

194 removes the independent sleeve33 lattice, programmed wrinkle waves and cuff roll integrator. Shoulder and arm transforms seed the fit. The two silk panels, pleated skirts and hanging lower pieces use solveFabric with distinct attachment and material constraints. The 195 study releases thirteen unique lower rear nodes from the old whole-edge pin. The last supported station lies at row 19 near the shoulder patch fade. That boundary is an inferred construction choice. Endpoints of both walls share the same node. The new lattice has 38 fixed and 307 free particles per sleeve before adding the corner mode.

196 uses the full skinned arm triangle indices from the unmasked body. Refit a spatial tree on every solve and intersect the shell, lining and binding grid. A contact normal drives a tapered displacement of both faces and walls together along each complete yarn. Retry up to four times and undo a step without fewer intersections. This projection can shift attachment points and strain transverse edges. It does not prove that every intersection is resolved. It currently acts on the rendered surface and does not feed the displacement back into particle velocities.

## Evidence

Build cloth194.py, cloth195.py and cloth196.py in order. Serve on 18995–18997. With the existing Chrome profile, use surface166 setup, travel185.run for challenge and faces and challenge182.capture with the 193 selection, adding bow 21 and 25 in 196. Run hemRoll193.follow for each. The extra two 195 reference shots are in bowControl. Run review192.py with the version, compare196.py and contacts196.py. The comparison uses default dressed geometry. A sample count refers to one time in one action, and hit counts refer to intersecting cloth triangles.

Six clips, 162 poses. 194 had nine hits in one swim pose, 195 had eleven in two swim and two bow poses, 196 had none. Compared to 195 the 158 other samples matched sleeve and lower garment measurements excluding fit time and displacement history. Thin projections rose from 32461 to 32530 and peak transverse error from 147.707 to 151.260 mm. Compared with 193 the new solver removed an extra simulation, but peak transverse error, area drift and thin projections all increased. Peak grain drift was 0.080003 mm. Gauge drift was 0.000282 mm, which does not establish surface thickness. Clip median times ranged from 286 to 578 ms per pose.

test_fabric195.cjs verifies the two calls to the shared solver, gravity with drag, substep partition, moving pins and topology. test_contact196.cjs takes a room folder and compares reused and rebuilt trees on captured data. On 195 swim step 25 the choice of the first intersecting skin triangle depends on tree traversal order, causing 0.687 mm drift for the left sleeve. ORDERED=1 selects ordered197.js by stable triangle ID and eliminated that particular difference offline. It has not been staged in 196. Replay161 on the thirteen 196 captures diverged from Chrome by 2.404 mm. Do not attribute that entire discrepancy to traversal order.

Open issues include attachment displacement, stiff and pointed folds, transverse stretch, projected thickness, transitions, full action and garment coverage, and sustained live performance.
