"""Measure source knee speeds in hip and scene coordinates. No viewer or simulation."""
import argparse
import hashlib
import json
import struct

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from focus316 import groups
from resume_cloth312 import ROOT, GLB, require


def load_glb():
    path = ROOT / 'rain82cloth319/amemori_sumiha.glb'
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == GLB, path)
    size, kind = struct.unpack_from('<I4s', raw, 12)
    require(kind == b'JSON' and raw[24+size:28+size] == b'BIN\0', 'GLB chunks')
    doc = json.loads(raw[20:20+size])

    def read(index):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        require(acc['componentType'] == 5126 and not view.get('buffer')
                and 'sparse' not in acc and 'byteStride' not in view, index)
        width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[acc['type']]
        offset = 28 + size + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        return np.frombuffer(raw, '<f4', acc['count'] * width, offset).reshape(-1, width)
    return doc, read


def speeds(doc, read, name):
    clip, = (a for a in doc['animations'] if a['name'] == name)
    nodes = doc['nodes']
    parent = {i: j for j, n in enumerate(nodes) for i in n.get('children', [])}
    def bone(label):
        i, = (i for i, n in enumerate(nodes) if n.get('name') == label)
        return i
    hip = bone('Hips')
    legs = [bone(side + 'LowerLeg') for side in ('Left', 'Right')]
    channels = {(c['target']['node'], c['target']['path']): clip['samplers'][c['sampler']]
                for c in clip['channels']}
    duration = float(max(read(s['input'])[-1, 0] for s in channels.values()))
    times = np.arange(round(duration * 30) + 1) / 30
    require(abs(times[-1] - duration) < 1e-6, 'Expected a 30 Hz endpoint')

    def track(i, key, default):
        sampler = channels.get((i, key))
        if not sampler:
            return np.tile(nodes[i].get(key, default), (len(times), 1))
        require(sampler.get('interpolation', 'LINEAR') == 'LINEAR', (name, i, key))
        t = read(sampler['input']).ravel()
        v = read(sampler['output'])
        if len(t) == 1:
            return np.tile(v, (len(times), 1))
        if key == 'rotation':
            return Slerp(t, Rotation.from_quat(v))(times.clip(t[0], t[-1])).as_quat()
        return np.stack([np.interp(times, t, axis) for axis in v.T], axis=1)

    def position(i, stop):
        p = np.zeros((len(times), 3))
        while i != stop:
            require(i is not None and 'matrix' not in nodes[i], 'Expected a TRS bone chain')
            rotation = Rotation.from_quat(track(i, 'rotation', [0, 0, 0, 1]))
            p = rotation.apply(p * track(i, 'scale', [1]*3)) + track(i, 'translation', [0]*3)
            i = parent.get(i)
        return p
    return [np.max([np.linalg.norm(np.diff(position(i, stop), axis=0), axis=1) * 30
                    for i in legs], axis=0) for stop in (hip, None)]


def measure(relative, scene, step):
    require(0 < step < len(relative) == len(scene), 'Need an interval on each side')
    window = slice(step-1, step+1)
    percentile = 100 * np.mean(relative <= relative[window].mean())
    return (*relative[window], *scene[window], percentile)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    clips = ('pet_s', 'getup', 'defeated', 'dodge_miss')
    parser.add_argument('clip', nargs='?', choices=clips)
    args = parser.parse_args()
    doc, read = load_glb()
    print('clip step hip_in hip_out scene_in scene_out hip_percentile (m/s, %)')
    for key in ([args.clip] if args.clip else clips):
        relative, scene = speeds(doc, read, 'chr_' + key)
        for step in (groups['first'] | groups['extra'])[key]:
            print(key, step, *[round(float(v), 3) for v in measure(relative, scene, step)])
