"""Measure the signed projection of the lining along the deformed shell normal."""
import json
import struct
import numpy as np
from cloth170 import room


def cuts(folder):
    data = (folder / "amemori_sumiha.glb").read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + size])
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            a = doc["accessors"][prim["attributes"]["POSITION"]]
            if a["count"] == 4674:
                v = doc["bufferViews"][a["bufferView"]]
                assert a["componentType"] == 5126 and v.get("byteStride", 12) == 12
                offset = 28 + size + v.get("byteOffset", 0) + a.get("byteOffset", 0)
                yield np.frombuffer(data, "<f4", 4674*3, offset).reshape(2,41,57,3).astype(float)


def normal(p):
    a = p[1:-1,2:] - p[1:-1,:-2]
    b = p[2:,1:-1] - p[:-2,1:-1]
    n = np.cross(a,b)
    mag = np.linalg.norm(n,axis=-1,keepdims=True)
    if mag.min() < 1e-10:
        raise ValueError("Degenerate chord")
    return n / mag


def triangles(mesh, cut, p, q):
    faces = np.array(mesh[0]+mesh[1]).reshape(-1,3)
    ids = faces[faces.max(axis=1)<2337]
    if len(ids)!=4480 or len(np.unique(ids,axis=0))!=4480:
        raise ValueError("Incomplete sleeve shell")

    def cross(points):
        a,b,c = points.reshape(-1,3)[ids].transpose(1,0,2)
        return np.cross(b-a,c-a)

    def length(v):
        return np.linalg.norm(v,axis=-1)

    ref = cross(cut[0])
    shell = cross(p)
    liner = cross(q)
    mag = length(shell)
    if np.min(mag)<1e-12:
        raise ValueError("Degenerate shell triangle")
    # The model winds the exterior outwards on all four panels.
    offset = (p-q).reshape(-1,3)[ids].mean(axis=1)
    signed = (shell*offset).sum(axis=1)/mag
    target = length((p-q).reshape(-1,3)[ids]).mean(axis=1)
    return dict(triangles=len(ids),areaPct=100*(mag.sum()/length(ref).sum()-1),
                reversedFaces=int((signed<0).sum()),thinFaces=int((signed<.5*target).sum()),
                opposedNormals=int(((shell*liner).sum(axis=1)<0).sum()),
                meanProjectionMm=float(1000*signed.mean()))


def measure(folder):
    data = json.loads((folder / 'surface/result.json').read_bytes())
    raw = list(cuts(folder))
    rows = []
    for sample in data['results']:
        for j, panel in enumerate(sample['panels']):
            state = next(m for m in sample['material'] if m['side'] == panel['side'])
            rest = np.array(state['rest'][j%2]).reshape(41,57,3)
            cut = min(raw,key=lambda a: np.max(abs(a[0]-rest)))
            err = np.max(abs(cut[0]-rest))
            if err > 1e-6:
                raise ValueError(err)
            p,q = np.array(panel['points']).reshape(2,41,57,3)
            delta = (q-p)[1:-1,1:-1]*1000
            sign = np.sign(normal(rest)[24,35] @ (cut[1,25,36]-cut[0,25,36]))
            gap = np.linalg.norm(delta,axis=-1)
            projected = sign*(normal(p)*delta).sum(axis=-1)
            loss = gap-projected
            rows.append(dict(motion=sample['motion'],panel=j,sign=int(sign),points=gap.size,
                **triangles(data['meshIds'][j],cut,p,q),
                reversed=int((projected<0).sum()),low=int((projected<.5*gap).sum()),
                meanLoss=float(loss.mean()),peakLoss=float(loss.max()),medianGap=float(np.median(gap))))
    print(len(rows),sum(a['points'] for a in rows),sum(a['reversed'] for a in rows),
          sum(a['low'] for a in rows),np.mean([a['meanLoss'] for a in rows]))
    print(max(rows,key=lambda a:a['low']))
    for key in ['triangles','reversedFaces','thinFaces','opposedNormals']:
        print(key,sum(a[key] for a in rows))
    print('Peak actual shell area error',max(abs(a['areaPct']) for a in rows))
    (folder/'surface/normal.json').write_text(json.dumps(rows,indent=2))


if __name__ == '__main__':
    measure(room)
