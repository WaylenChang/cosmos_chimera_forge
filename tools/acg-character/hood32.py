"""Post-skin triangle overlap counts, evaluated by Blender on the room samples."""
import base64
import json
from pathlib import Path
import sys
import numpy as np
from mathutils.bvhtree import BVHTree

folder = Path(sys.argv[-1])
rows = {}
for path in sorted(folder.glob('roen-*.mesh')):
    sample = json.loads(path.read_bytes())
    trees = {}
    for name, (positions, indices, groups) in sample.items():
        vertices, faces = [np.frombuffer(base64.b64decode(x), '<f4').reshape(-1,3) for x in (positions, indices)]
        if not len(faces) or not np.isfinite(vertices).all():
            raise ValueError(name)
        if name=="hood": hood_v, hood_f=vertices,faces.astype(int)
        trees[name] = BVHTree.FromPolygons(vertices.tolist(),faces.astype(int).tolist(),all_triangles=True)
    row = {}
    for name in ('hair','phones'):
        hits = trees['hood'].overlap(trees[name])
        row[name] = len(hits)
        if hits:
            points=hood_v[hood_f[[i for i,j in hits]]].mean(1)*1000
            print(points.min(0),points.max(0),[n for a,b,n,_ in sample[name][2] if any(a<=j<b for i,j in hits)])
            print(path.stem, name, len(hits), [n for a,b,n,_ in sample['hood'][2] if any(a<=i<b for i,j in hits)])
    row["hairPhones"]=len(trees["hair"].overlap(trees["phones"]))
    rows[path.stem] = row
if not rows:
    raise ValueError('No hood samples')
print(len(rows), 'samples', {k:sum(r[k] for r in rows.values()) for k in row})
(folder/'hood32.json').write_text(json.dumps(rows,indent=2))


