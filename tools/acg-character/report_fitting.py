"""Summarize the room's sampled edge diagnostics and recheck the serialized skin."""
import hashlib
import json
from html import escape

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from build_static_fitting import PROFILES, art, read


def inspect(path):
    g, b = read(path)
    node, = [n for n in g['nodes'] if n.get('extras', {}).get('fittingOnlyLayer') == 'body']
    primitive, = g['meshes'][node['mesh']]['primitives']

    def raw(i, dtype, cols):
        a = g['accessors'][i]
        offset = g['bufferViews'][a['bufferView']]['byteOffset'] + a.get('byteOffset', 0)
        count = a['count'] * (3 if a['type'] == 'VEC3' else 1)
        return np.frombuffer(b, dtype, count, offset).reshape(-1, cols)

    vertices = raw(primitive['attributes']['POSITION'], '<f4', 3)
    triangles = raw(primitive['indices'], '<u4', 3)
    edges = np.vstack([triangles[:, [0,1]], triangles[:, [1,2]], triangles[:, [2,0]]])
    unique, count = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    graph = coo_matrix((np.ones(len(edges)), edges.T), shape=(len(vertices),)*2)
    if (not np.all(count == 2) or len(vertices)-len(unique)+len(triangles) != 2
            or len(np.unique(edges, axis=0)) != len(edges)
            or connected_components(graph, directed=False)[0] != 1):
        raise ValueError(f'Invalid closed surface: {path}')
    return len(vertices), [a['name'] for a in g['animations']]


def report():
    root = art/'fitting'
    html = ['''<!doctype html><meta charset="utf-8"><title>Fitting review</title>
<style>body{font:16px system-ui;max-width:1080px;margin:40px auto;background:#12212b;color:#dfeded}
table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:6px;border-bottom:1px solid #345}
h2,summary,a{color:#7bdcc5}summary{padding:14px;cursor:pointer}small{color:#b5cbd8}</style>
<h1>Fitting review · body layer</h1>
<p>Edge length relative to bind pose at 30 Hz plus clip endpoints. Each side uses sampled edges near joints.
Ratios are local mesh measurements. They cannot establish muscle volume, visual acceptance or collision clearance.
Region labels approximate the location in the bind pose. The review excludes transitions and equipment.</p>''']
    for role in PROFILES:
        path = root/(role+'.glb')
        size, names = inspect(path)
        data = json.loads((root/(role+'-scan.json')).read_bytes())
        clips = data['clips']
        if [c['name'] for c in clips] != names or not data['currentKey'].endswith(role+':astra_fit'):
            raise ValueError(role)
        frames = sum(c['frames'] for c in clips)
        print(role, size, len(names), frames)
        html.append(f'<h2>{role}</h2><p>{size:,} vertices · closed and connected · {len(names)} clips · {frames:,} samples</p>')
        html.append(f'<small>GLB SHA-256 {hashlib.sha256(path.read_bytes()).hexdigest()}</small>')
        html.append('<table><tr><th>Region</th><th>Peak stretch</th><th>Clip</th><th>Seconds</th><th>Shortest ratio</th></tr>')
        for key in sorted(data['edges']):
            peak, name, time = max((c['regions'][key]['max'],c['name'],c['regions'][key]['at']) for c in clips)
            low = min(c['regions'][key]['min'] for c in clips)
            html.append(f'<tr><td>{key}</td><td>{peak:.2f}×</td><td>{escape(name)}</td><td>{time:.3f}</td><td>{low:.3f}×</td></tr>')
        html.append('</table><details><summary>All clips by peak stretch</summary><table>')
        for c in sorted(clips,key=lambda c:max(r['max'] for r in c['regions'].values()),reverse=True):
            peak, region, time = max((r['max'],k,r['at']) for k,r in c['regions'].items())
            html.append(f'<tr><td>{escape(c["name"])}</td><td>{region}</td><td>{peak:.2f}×</td><td>{time:.3f} s</td></tr>')
        html.append(f'</table></details><a href="{role}-scan.json">Raw measurements</a>')
    (root/'body-review.html').write_text('\n'.join(html),encoding='utf8')


if __name__ == '__main__':
    report()
