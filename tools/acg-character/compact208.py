"""Retain stress measurements and photos, then drop redundant raw stress captures."""
import base64
import json
import numpy as np
from cloth208 import base,room,digest


def compact_stress(folder):
    root=folder/'stressShots'
    raw=root/'result.json'
    record=root/'measurements.json'
    if folder not in (base,room) or raw.resolve()!=raw.absolute():
        raise ValueError(raw)
    if not raw.exists():
        return json.loads(record.read_bytes())
    served=json.loads((root/'served.json').read_bytes())
    if served['studio.js']!=digest(folder/'studio.js'):
        raise ValueError('Player drift')
    measurements={}
    for r in json.loads(raw.read_bytes())['results']:
        key=r['motion']
        if not key.isidentifier() or key in measurements:
            raise ValueError(key)
        p=np.array([piece['points'][:2337] for piece in r['panels']]).reshape(4,41,57,3)
        q=np.array([a[:2337*3] for a in r['source']]).reshape(p.shape)
        def length(grid):
            return np.linalg.norm(np.diff(grid,axis=2),axis=3).sum(axis=2)
        widths=(length(p)-length(q))*1000
        measurements[key]=dict(widths=widths.tolist(),photos=[])
        if len(r['pictures'])!=3:
            raise ValueError(key)
        for j,url in enumerate(r['pictures']):
            photo=root/f'{key}_{j}.jpg'
            if photo.resolve()!=photo.absolute():
                raise ValueError(photo)
            data=base64.b64decode(url.split(',',1)[1],validate=True)
            if not data.startswith(b'\xff\xd8') or not data.endswith(b'\xff\xd9'):
                raise ValueError(photo)
            photo.write_bytes(data)
            if photo.read_bytes()!=data:
                raise IOError(photo)
            measurements[key]['photos'].append(photo.name)
    if len(measurements)!=8:
        raise ValueError('Incomplete stress run')
    record.write_text(json.dumps(measurements,allow_nan=False))
    if json.loads(record.read_bytes())!=measurements:
        raise IOError(record)
    return measurements


def finish():
    for filename in ['review.html','summary.json','signed.json','lower.json','browserReplay208.json']:
        if not (room/filename).stat().st_size:
            raise ValueError(filename)
    first,last=map(compact_stress,(base,room))
    if first.keys()!=last.keys():
        raise ValueError('Stress poses differ')
    for folder in (base,room):
        raw=folder/'stressShots/result.json'
        if raw.exists():
            raw.unlink()
    for key in first:
        print(key,*[round(np.max(np.abs(r[key]['widths'])),3) for r in (first,last)])


if __name__=='__main__':
    finish()
