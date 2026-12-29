"""Read-only audit of focused Amemori runs. Never start a room or rewrite evidence."""
import argparse
import json
import math
import re
from collections import Counter

from PIL import Image

import resume_cloth312 as archive
from compare317 import groups
from focus316 import groups as controls, schedule
from resume_cloth312 import GLB, MODEL, ROOT, require

PINS = {
    316: (19116, '08fd6938399db24cc60f3c9ca48a583617a4694a67944737c353b1d0ada97ebd'),
    317: (19117, '6456cbe50e6c8f06417d0d1fca9aacda9691b31d5a94aac26381a6a096cd271e'),
}
ORIGINAL = 'pack middle bottoms hat footwear hands ear'.split()
OFF = 'inner outer studio_frames'.split()


def validate_clip(clip, plan):
    index, name, steps, total = plan
    require(clip['name'] == name and clip['id'] == f'clip:{index}:{name}', name)
    require(math.isfinite(clip['duration']) and math.ceil(clip['duration'] * 30 - 1e-7) + 1 == total, name)
    require(clip['advanced'] == total and [r['step'] for r in clip['rows']] == steps, name)
    for r in clip['rows']:
        label = (name, r['step'])
        require(r['t'] == min(r['step'] / 30, clip['duration']), label)
        require(len(r['pieces']) == 45 and len(r['hits']) == 4, label)
        for p in r['pieces'].values():
            require(len(p) == 7 and all(math.isfinite(v) and v >= 0 for v in p), label)
        require(all(math.isfinite(v) and v >= 0 for v in r['extension'].values()), label)
        require(len(dict(r['thighs'])) == len(r['thighs']), label)
        require(all(len(h) == 2 and isinstance(h[1], int) and h[1] >= 0
                    for _, hits in r['thighs'] for h in hits), label)


def load(version, suffix, names=None):
    require(re.fullmatch(r'[A-Za-z0-9_-]+', suffix), suffix)
    path = ROOT / f'focus{version}_{suffix}'
    def read(file):
        return json.loads((path / file).read_bytes())
    require(read('served.json') == {MODEL: GLB, 'studio.js': PINS[version][1]}, path)
    m = read('mount.json')
    require(m['role'] == 'amemori_sumiha' and m['layer'] == 'dressed' and m['bend'], path)
    for slot in ORIGINAL + OFF:
        require(m['outfit'][slot] == ('original' if slot in ORIGINAL else 'off'), slot)
    timing = read('timing.json')
    plan = timing['plan']
    if names is None:
        names = [p[1].removeprefix('chr_') for p in plan]
        require(set(names) <= set().union(*groups.values()), names)
    require(plan == schedule(names) and 0 < timing['seconds'] < math.inf, path)
    rows = (path / 'clips.jsonl').read_bytes().splitlines()
    require(len(rows) == len(plan), path)
    clips = {}
    for line, item in zip(rows, plan, strict=True):
        clip, = json.loads(line)
        validate_clip(clip, item)
        with Image.open(path / f'{item[0]}.jpg') as image:
            require(image.size == (288 * len(item[2]), 1440), item)
            image.verify()
        clips[clip['name']] = clip
    print(path.name, sum(p[3] for p in plan), 'advanced,', sum(len(p[2]) for p in plan),
          'sampled,', round(timing['seconds'], 2), 's')
    return clips


def contacts(row):
    return Counter((piece, limb, face) for piece, hits in row['thighs'] for limb, face in hits)


def metrics(row):
    return [sum(p[k] for p in row['pieces'].values()) for k in (4, 5)] + [
        contacts(row).total(), sum(map(len, row['hits']))]


def audit(base, trial):
    totals = [Counter(), Counter()]
    added = removed = 0
    worst = {}
    for name, c in trial.items():
        old = base[name]
        for key in ('duration', 'advanced', 'id'):
            require(old[key] == c[key], (name, key))
        for a, b in zip(old['rows'], c['rows'], strict=True):
            tag = (name, a['step'])
            require((a['step'], a['t']) == (b['step'], b['t']), tag)
            require(a['pieces'].keys() == b['pieces'].keys(), tag)
            require(a['extension'].keys() == b['extension'].keys(), tag)
            x, y = contacts(a), contacts(b)
            added += (y - x).total()
            removed += (x - y).total()
            for dest, r in zip(totals, (a, b)):
                dest.update(dict(zip(('reverse', 'opposed', 'thigh', 'arm'), metrics(r))))
            cx, cy = Counter(), Counter()
            for dest, records in ((cx, x), (cy, y)):
                for (piece, _, _), count in records.items():
                    dest[piece] += count
            for piece, count in (cy - cx).items():
                print('Increased thigh count', *tag, piece, count)
            for piece, p in a['pieces'].items():
                for k, label in enumerate(('warp','innerWarp','width','innerWidth','reverse','opposed','gauge')):
                    delta = b['pieces'][piece][k] - p[k]
                    if delta > worst.get(label, (.001,))[0]:
                        worst[label] = (delta, *tag, piece)
            for key, v in a['extension'].items():
                delta = b['extension'][key] - v
                if delta > worst.get('extension', (.001,))[0]:
                    worst['extension'] = (delta, *tag, key)
            if metrics(a) != metrics(b) or x != y:
                print(*tag, metrics(a), '->', metrics(b), 'removed', (x-y).total(), 'added', (y-x).total())
    print('316 -> 317', *(dict(t) for t in totals))
    print('Thigh records removed', removed, 'added', added)
    for label, (delta, *where) in sorted(worst.items()):
        print('Largest increase', label, round(delta, 6), *where)
    return totals, removed, added


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='Verify existing 316 and 317 loopback rooms')
    parser.add_argument('--run', help='Check one fresh focus317_SUFFIX instead of the archived pair')
    args = parser.parse_args()
    archive.PINS.update(PINS)
    for v in PINS:
        archive.verify(v, args.live)
    import survey317
    survey317.verify()
    base = {}
    for suffix, names in controls.items():
        base.update(load(316, suffix, list(names)))
    if args.run:
        trial = load(317, args.run)
    else:
        trial = {}
        for suffix, names in groups.items():
            trial.update(load(317, suffix, names))
    audit(base, trial)
    print('Evidence only. Check dressed views, natural motion, seams and hidden contact separately.')


if __name__ == '__main__':
    main()
