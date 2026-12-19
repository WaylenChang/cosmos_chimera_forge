"""Compare moving hair against the same pose without additive swing."""
import base64
import json
import sys
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

folder = Path(sys.argv[-1])
results = []
for path in sorted(folder.glob('*.mesh')):
    meshes = {}
    for key, pair in json.loads(path.read_bytes()).items():
        vertices, faces = [np.frombuffer(base64.b64decode(v), '<f4').reshape(-1, 3) for v in pair]
        faces = faces.astype(int)
        assert len(faces) and np.isfinite(vertices).all()
        meshes[key] = (BVHTree.FromPolygons(vertices.tolist(), faces.tolist(), all_triangles=True), vertices, faces)
    row = dict(sample=path.stem)
    for target in ['skin', 'clothes']:
        tree = meshes[target][0]
        before, after = [set(meshes[k][0].overlap(tree)) for k in ['still', 'hair']]
        _, v, f = meshes['hair']
        def bounds(hits):
            if not hits:
                return []
            p = v[f[[a for a, b in hits]]].mean(axis=1)*1000
            return np.round([p.min(axis=0),p.max(axis=0)],1).tolist()
        row[target] = dict(still=len(before), moving=len(after), new=len(after-before),
                           cleared=len(before-after), region=bounds(after), added=bounds(after-before))
    results.append(row)
    print(path.stem, *[(row[t]['still'],row[t]['moving']) for t in ['skin','clothes']],flush=True)
(folder/'crossings.json').write_text(json.dumps(results,indent=2))
