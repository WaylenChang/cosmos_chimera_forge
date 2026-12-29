"""Read-only cut audit. No browser launch, worker restart or archive writes."""
import argparse
import json
import math
from collections import Counter
from itertools import islice

import resume_cloth312 as archive
from compare313 import compare
from resume_cloth312 import folder, records, require

PINS = {
    313: (19113, 'ba0a9b2a3f55962c6653802b4e28f820cc91c361025c4098a759d86ea9779951'),
    314: (19114, '9f8cb433170693b963f0a31fa8279d0f4dca1064314fa2b0d286de6827572128'),
    315: (19115, 'c81a96057d18c8dfc3dc5efabdfeea83a25eb7eea9b31aa8dd536f1e39a2acfa'),
}
GROUPS = ('Red skirt', 'Over skirt', 'Apron', 'ribbon', 'trim', 'hardware', 'strap')


def flags(clip):
    rows = clip['rows']
    return {
        'reversed': any(x[4] for r in rows for x in r['pieces'].values()),
        'opposed': any(x[5] for r in rows for x in r['pieces'].values()),
        'thigh': any(r['thighs'] for r in rows),
        'arm': any(any(r['hits']) for r in rows),
    }


def extensions(clip):
    peaks = {}
    for i, row in enumerate(clip['rows']):
        for key in GROUPS:
            value = row['extension'][key]
            require(math.isfinite(value) and value >= 0, (clip['name'], i, key))
            if key not in peaks or value > peaks[key][0]:
                peaks[key] = (value, clip['name'], i)
    return peaks


def sparse_cells(path):
    """Flag nearly black tiles on the black 309 survey background."""
    from PIL import Image
    with Image.open(path) as image:
        require(image.size == (1440, 864), path)
        gray = image.convert('L')
        for row, angle in enumerate(('front', 'side', 'rear-oblique')):
            for col in range(5):
                x, y = 288*col, 288*row
                tile = gray.crop((x, y, x+288, y+288))
                if sum(tile.histogram()[24:]) < 288*288*.01:
                    yield f'{angle}@{col*25}%'


def summarize(clips):
    counts = Counter()
    peaks = {}
    above = Counter()
    for clip in clips:
        failed = flags(clip)
        counts.update(failed)
        counts['clear'] += not any(failed.values())
        for key, item in extensions(clip).items():
            peaks[key] = max(peaks.get(key, item), item)
            above[key] += item[0] > 1
    print('315 lower orientation and contact screen only', dict(counts))
    for key, (mm, name, step) in peaks.items():
        print(f'{key:12} {mm:10.6f} mm at {name} step {step}, actions over 1 mm: {above[key]}')


def paired(baseline, candidate):
    totals = [0, 0]
    increases = Counter()
    seen = set()
    for old, new in zip(baseline, candidate, strict=True):
        delta = compare(old, new)
        name = delta['name']
        require(name not in seen, name)
        seen.add(name)
        clear = [not any(flags(c).values()) for c in (old, new)]
        for i, ok in enumerate(clear):
            totals[i] += ok
        if clear[0] != clear[1]:
            print('New failure' if clear[0] else 'Recovered', name)
        for step, piece, metric, *_ in delta['new']:
            label = piece if piece in ('thighs','hits') else metric
            if label in ('reverse','opposed','thighs','hits'):
                increases[label] += 1
                print('New or increased', name, step, piece, metric)
    require(seen, 'No matched actions')
    print('Matched actions', len(seen), 'clear 309 / 315', totals, 'local increases', dict(increases))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', type=int, nargs='+', choices=[309,*PINS], default=[])
    parser.add_argument('--trials', action='store_true', help='Also inspect 313 and 314 jobs')
    parser.add_argument('--sheets', action='store_true', help='Flag sparse cells in 315 review sheets')
    args = parser.parse_args()
    archive.PINS.update(PINS)
    errors = []
    for v in dict.fromkeys([315,309,*([313,314] if args.trials else []),*args.live]):
        try:
            archive.verify(v, v in args.live)
            archive.inspect_job(v, f'survey{v}', 159, 5935)
        except Exception as exc:
            errors.append(f'{v}: {exc}')
    job = folder(315)/'survey315'
    require(not any(e.startswith('315:') for e in errors), errors)
    receipt = json.loads((job/'complete.json').read_bytes())
    require(receipt['served'] == json.loads((job/'served.json').read_bytes()), '315 receipt drift')
    clips = list(records(job/'clips.jsonl'))
    summarize(clips)
    if args.sheets:
        flagged = 0
        for index, clip in enumerate(clips):
            sparse = list(sparse_cells(job/f'{index}.jpg'))
            if sparse:
                print('Check framing', index, clip['name'], *sparse)
                flagged += 1
        print('Sheets flagged for visual inspection', flagged)
    if not any(e.startswith('309:') for e in errors):
        control = folder(309)/'survey309'
        baseline = list(records(control/'clips.jsonl'))
        require(len(baseline) <= len(clips), 'Unexpected control length')
        paired(baseline, islice(clips, len(baseline)))
    if errors:
        raise SystemExit('\n'.join(errors))


if __name__ == '__main__':
    main()
