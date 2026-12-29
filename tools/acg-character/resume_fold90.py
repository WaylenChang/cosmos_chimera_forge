"""Read-only preflight for 88b, 89 and 90. No browser or room startup."""
import argparse
import math
from pathlib import Path
import subprocess

from check_sleeve_builders import check_builders
from resume_amemori import (CLIPS, PORTS, ROOT, ROOMS, check_climb, check_room,
                            evidence, read, require)
from verify_fold90 import compare, contacts

HERE = Path(__file__).resolve().parent
STUDIES = (88, 89, 90)


def check_grid(rows):
    require(len(rows) == 8, 'Expected eight contact samples')
    for clip in CLIPS:
        times = [r['t'] for r in rows if r['name'] == clip]
        require(len(times) == 4 and times[1] > 0 and
                all(math.isclose(t, i * times[1]) for i, t in enumerate(times)),
                f'Wrong contact phases for {clip}')
    for row in rows:
        hits = row['hits']
        require(all(type(n) is int and n >= 0 for n in hits.values()), 'Invalid pair count')
        require(sum('|' not in k and k.startswith('Draped silk') for k in hits) == 4,
                'Missing silk panel')
        subset = [k for k in hits if k.startswith('separate:')]
        require(len(subset) == 2 and all(hits[k] <= hits[k.split(':', 1)[1]] for k in subset),
                'Invalid opposing-face subset')


def check_dense(rows):
    check_climb(rows)
    for row in rows:
        for field, size in [('bones', 276 * 16), ('loads', 24)]:
            values = row[field]
            require(len(values) == size and all(map(math.isfinite, values)), field)
        for p in row['values']:
            for key, size in [('bands', 4), ('paths', 4), ('strain', 3)]:
                require(len(p[key]) == size and all(math.isfinite(x) and x > 0 for x in p[key]), key)
            require(math.isclose(sum(p['bands'][:2]), p['area']) and p['seam'] == 0,
                    'Area mismatch or open stitch')
            require(p['strain'] == sorted(p['strain']) and p['maxEdge'] >= p['strain'][-1]
                    and math.isfinite(p['maxEdge']), 'Invalid edge ratios')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', type=int, nargs='+', choices=STUDIES, default=[])
    args = parser.parse_args()
    for version in STUDIES:
        check_room(version, version in args.live)
        print(ROOMS[version][0], PORTS[version], 'live' if version in args.live else 'archive')
    check_builders()
    check_climb(evidence(88, 'dense161926')['results'])
    check_climb(evidence(89, 'replay89')['results'])
    for version in (89, 90):
        check_dense(evidence(90, f'dense{version}', version)['results'])
    check_grid(evidence(90, 'hit90')['results'])
    room = ROOT / ROOMS[90][0]
    check_grid(read(room/'snap/classified.json'))
    for name in ('motion88', 'silk89', 'fold90'):
        subprocess.run(['node', HERE/f'test_{name}.cjs'], check=True)
    subprocess.run(['node', HERE/'contact90.cjs', '--check'], check=True)
    result = contacts()
    result.update(compare())
    stored = read(room/'comparison.json')
    require(all(stored[k] == result[k] for k in ('counts', 'changes', 'rows')), 'Report drift')
    for clip in CLIPS:
        require(all(math.isclose(x, y) for x, y in zip(stored['speed'][clip],
                result['speed'][clip], strict=True)), 'Velocity report drift')
    print('Matched 95 frames and eight contact poses. Local evidence only.')


if __name__ == '__main__':
    main()
