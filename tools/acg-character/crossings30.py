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
    sample = json.loads(path.read_bytes())
    for key, pair in sample.items():
        vertices, faces = [np.frombuffer(base64.b64decode(v), '<f4').reshape(-1, 3) for v in pair[:2]]
        faces = faces.astype(int)
        assert len(faces) and np.isfinite(vertices).all()
        meshes[key] = (BVHTree.FromPolygons(vertices.tolist(), faces.tolist(), all_triangles=True), vertices, faces)
    row = dict(sample=path.stem)
    groups=sample['clothes'][2]
    for target in ['skin', 'clothes']:
        tree = meshes[target][0]
        before, after = [set(meshes[k][0].overlap(tree)) for k in ['still', 'hair']]
        _, v, f = meshes['hair']
        def bounds(hits):
            if not hits:
                return []
            p = v[f[[a for a, b in hits]]].mean(axis=1)*1000
            return np.round(np.array([p.min(axis=0),p.max(axis=0)],float),1).tolist()
        row[target] = dict(still=len(before), moving=len(after), new=len(after-before),
                           cleared=len(before-after), region=bounds(after), added=bounds(after-before))
        if target=='clothes':
            counts={}
            for start,end,name,slot in groups:
                kind='cap' if name.startswith(('Studio_hat','Cap_band','Soft_crown')) else slot
                counts[kind]=counts.get(kind,0)+sum(start<=b<end for a,b in after)
            row['groups']=counts
    results.append(row)
    print(path.stem, *[(row[t]['still'],row[t]['moving']) for t in ['skin','clothes']],flush=True)
(folder/'crossings.json').write_text(json.dumps(results,indent=2))


# Include fixed locks, the cap base and the procedural overlay in the
# hat pass. Amemori's original ornament has no cap shell.
out = {}
for path in sorted(folder.glob('*.cap')):
    data = json.loads(path.read_bytes())
    if not data['clothes'][0]:
        if not path.name.startswith('amemori_sumiha-original-'):
            raise ValueError(f'Missing hat shell in {path.name}')
        continue
    trees = []
    for key in ['hair', 'still', 'clothes']:
        vertices, faces = [np.frombuffer(base64.b64decode(a), '<f4').reshape(-1, 3) for a in data[key][:2]]
        assert len(faces) and np.isfinite(vertices).all()
        trees.append(BVHTree.FromPolygons(vertices.tolist(), faces.astype(int).tolist(), all_triangles=True))
    out[path.name] = [len(tree.overlap(trees[2])) for tree in trees[:2]]
    print(path.name, out[path.name])
(folder/'caps.json').write_text(json.dumps(out, indent=2))
