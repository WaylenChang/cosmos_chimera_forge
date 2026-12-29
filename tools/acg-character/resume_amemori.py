"""Read-only preflight for the archived Amemori 85-87 studies."""
import argparse
import hashlib
import json
import math
from http.client import HTTPConnection
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'Art/_incoming/astraArt18/fitting'
MODEL = 'amemori_sumiha-astra_fit.glb'
GLB = '0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1'
ROOMS = {
    85: ('rain82swing85', '39ec608155e4842fe654b4df7c89879d807b5ccdceaef98e35f90a459e256918'),
    86: ('rain82cloth86', 'df070775503cebee1bc7f5145257d669b13d693e5ec09ff37d2df95ec245e877'),
    87: ('rain82climb87', 'dfb31ac54e1501aa80e84f98e720366763a775dd02c55987c5a0ef4d6295b4ed'),
    88: ('rain82motion88b', '18c50a4185ec061246cfe2fdee0298ed8e8dc3ea08b93822d84baa21a4d47fc0'),
    89: ('rain82silk89', '8467ddb648cfb9336e5c9224fb7129e25a9a4f3faf58ea3a4066c42d451c8d09'),
    90: ('rain82silk90', '61ad2e074c238c82cbd5c432ac30c443e5f8dd1ac8e20cb4c134e2593b3747ff'),
    91: ('rain82silk91', '2a8e9e9895ec06a73829b863118119174d527c2b19def94b2702c916cecf0ece'),
    92: ('rain82silk92', '91cd5d44e699bc92e609bc6f1e4ecb12061cb8b549b1b00b7041306e6f0ab4b6'),
}
LEGACY = (85, 86, 87)
PORTS = {85: 18885, 86: 18886, 87: 18887, 88: 18889, 89: 18890, 90: 18891, 91: 18892, 92: 18893}
CLIPS = {'chr_climb_idle': 62, 'chr_climb_move': 33}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def pins(version):
    return {'studio.js': ROOMS[version][1], MODEL: GLB}


def evidence(version, run, control=None):
    folder = ROOT / ROOMS[version][0] / run
    require(read(folder/'served.json') == pins(control or version), f'Mixed inputs {folder}')
    mount = read(folder/'mount.json')
    require(mount['role'] == 'amemori_sumiha' and mount['layer'] == 'dressed'
            and mount['bend'], f'Wrong mount {folder}')
    for slot in 'middle bottoms hands footwear hat ear pack inner outer studio_frames'.split():
        expected = 'off' if slot in ('inner', 'outer', 'studio_frames') else 'original'
        require(mount['outfit'].get(slot) == expected, f'{folder} {slot}')
    return read(folder/'result.json')


def check_room(version, live):
    folder = ROOT / ROOMS[version][0]
    port = PORTS[version]
    require(read(folder/'stage.json')['port'] == port, f'Wrong port {folder}')
    for name, expected in pins(version).items():
        with (folder/name.replace('-astra_fit', '')).open('rb') as source:
            require(hashlib.file_digest(source, 'sha256').hexdigest() == expected, str(source.name))
        if live:
            conn = HTTPConnection('127.0.0.1', port, timeout=20)
            try:
                conn.request('GET', '/' + name)
                response = conn.getresponse()
                require(response.status == 200 and hashlib.sha256(response.read()).hexdigest() == expected,
                        f'Served drift {port}/{name}')
            finally:
                conn.close()


def check_climb(rows):
    require(len(rows) == sum(CLIPS.values()), 'Unexpected sample count')
    for clip, count in CLIPS.items():
        seq = [r for r in rows if r['name'] == clip]
        require([r['j'] for r in seq] == list(range(count)), 'Missing climb frame')
        dt = seq[1]['t']
        require(.032 < dt < .034, 'Unexpected sampling rate')
        for j, row in enumerate(seq):
            require(math.isclose(row['t'], j % (count-2)*dt, abs_tol=1e-9), 'Clock or wrap drift')
            panels = row['values']
            require(len(panels) == len({p['n'] for p in panels}) == 4 and
                    sorted(p['side'] for p in panels) == ['Left']*2 + ['Right']*2, 'Panel inventory')
            for panel in panels:
                cols = panel['columns']
                require([c['k'] for c in cols] == [14,22,30,38,46,52,56], 'Material stations')
                for c in cols[2:]:
                    drop = c['root'][1] - c['end'][1]
                    require(math.isfinite(drop) and drop > 0 and math.isclose(drop, c['drop']),
                            f'Inverted or inconsistent strip {clip} {j}')
                require(0 <= cols[-1]['up'] <= .0001, 'Rising cuff edge')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', type=int, choices=LEGACY, nargs='+', default=[])
    args = parser.parse_args()
    shared = ROOT / 'hang61fit63c'
    for style in ('original','alternate'):
        for prefix in ('','chr_idle-','chr_walk-','chr_run-'):
            path = shared / f'{prefix}{style}.bin'
            size = path.stat().st_size
            require(size and size % (2337*3*4*4) == 0, f'Incomplete gait grid {path}')
    require(len(read(shared/'original.json')['bones']) == 276, 'Wrong sleeve rig')
    for version in LEGACY:
        check_room(version, version in args.live)
    for version, run, clips, frames in [(85,'test150647',158,5748), (86,'cat152842',159,5935)]:
        rows = evidence(version, run)['rows']
        require(len(rows) == len({r['id'] for r in rows}) == clips and
                sum(r['frames'] for r in rows) == frames and
                all(math.isfinite(r['speed']) and math.isfinite(r['travel']) for r in rows),
                f'Incomplete catalog {version}')
    swing = evidence(85,'test150624')
    cloth = evidence(86,'test152811')
    require(len(swing['rows']) == 128 and len(cloth['rows']) == 75 and
            len(cloth['controls']) == 8, 'Incomplete worn samples')
    require(all(0 <= x <= .001 for x in [swing['summary']['worst'], *swing['summary']['samples'],
            *(cloth['summary'][k] for k in ('repeat','bones','garment'))]), 'Repeat or remount drift')
    check_climb(evidence(87,'dense155555')['results'])
    for version, base, trial, count in [(86,'base152454','fit152826',6),
                                         (87,'hitsBase154847','finalHit155625',8)]:
        def grid(run, owner):
            rows = evidence(version,run,owner)['results']
            keys = {(r['name'],r['t']) for r in rows}
            require(len(keys) == len(rows) == count, 'Duplicate or missing contact rows')
            return keys
        require(grid(base,version-1) == grid(trial,version), 'Mismatched contacts')
    print('85-87 archive verified. Live checks:', args.live)
    print('95 climb frames passed direction checks. Contact and adoption remain open.')


if __name__ == '__main__':
    main()
