"""Read-only Amemori 322 recovery. Offline unless --live is requested."""
import argparse
import hashlib
import math
from statistics import mean
from urllib.request import urlopen

from resume_cut319 import MODEL, GLB, compare, ref, require
from survey322 import candidate, room, PIN

SELECTED = '7943f4352c356cc770a22743973d88790daf133affd78f4a80766b0a4db93f8c'
REJECTED = {
    'slip': '75375406b9c4163088d4d14c49c3abf51baeb6bc72fbcb15352d9bb60c88ce5c',
    'field': '1be90494c65e659668303be1b4907ba866b5670597cd3580bd910dd6e35768ec',
    'velocity': '2c70ec197b1ab185d80f0f3d94b089b262a08d46bc11f05cfafe1ae16aa1387a',
}
ACTIONS = {'chr_pet_s', 'chr_getup', 'chr_defeated', 'chr_dodge_miss'}
METRICS = ('warp', 'inner warp', 'width', 'inner width', 'reversed', 'opposed', 'gauge')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_history(rows):
    # These archived windows contain four full substeps per layer.
    require(len(rows) == 8, 'Incomplete slip history')
    for i, (red, active, travel, friction) in enumerate(rows):
        require(red is (i < 4), 'Unexpected layer order')
        require(type(active) is int and 0 <= active <= 288, 'Invalid contact count')
        require(all(math.isfinite(v) and v >= 0 for v in (travel, friction)), 'Bad slip data')
        require(active or not friction, 'Friction without contact')


def compression(before, after, layer):
    def chord(piece):
        pairs = zip(piece['anchor'], piece['hem'], strict=True)
        return mean(math.dist(a, b) for a, b in pairs)

    keys = [k for k in before['pieces'] if before['extra'][k]['part'] == layer]
    require(len(keys) >= 5, layer)
    chosen = sorted(keys, key=lambda k: chord(before['extra'][k]))[:5]
    gain, drop = [], []
    for key in chosen:
        x, y = before['extra'][key], after['extra'][key]
        require(x['part'] == y['part'], key)
        gain.append(chord(y) - chord(x))
        drop.append(mean(a[1]-b[1] for a, b in zip(x['hem'], y['hem'], strict=True)))
    return round(1000*mean(gain), 3), round(1000*mean(drop), 3)


def load_sets(version, names):
    result = {}
    for name in names:
        clips = ref.load(version, name)
        require(not result.keys() & clips.keys(), 'Duplicate action')
        result.update(clips)
    return result


def summarize(base, clips, rejected=False):
    items, rows = [], []
    for name, clip in clips.items():
        pairs = list(compare(base[name], clip))
        print(name, clip['advanced'], 'ticks', len(pairs), 'poses')
        for x, y, lost, new in pairs:
            step = y['step']
            check_history(y['slip'])
            rows.append((x, y))
            if lost or new:
                raise ValueError((name, step, 'removed/added', ref.contacts(x)-ref.contacts(y),
                                  ref.contacts(y)-ref.contacts(x)))
            for key, metrics in y['pieces'].items():
                a, b = x['extra'][key], y['extra'][key]
                require(a['part'] == b['part'], key)
                if not rejected:
                    require(a['anchor'] == b['anchor'], ('Pin drift', name, step, key))
                items.append((name, step, key, x, y))
                for j in (() if rejected else (4, 5)):
                    if metrics[j] > x['pieces'][key][j]:
                        print('Increase', name, step, key, METRICS[j], x['pieces'][key][j], '->', metrics[j])
            if name == 'chr_pet_s':
                print(step, 'chord gain/drop mm', *(compression(x, y, layer)
                      for layer in ('Red skirt', 'Over skirt')))
    totals = [[sum(ref.metrics(pair[h])[j] for pair in rows) for j in range(3)] for h in (0, 1)]
    print('Reversed, opposed, thigh', totals, 'cut poses', len(items))
    if rejected:
        print('Peak pin drift mm', max((1000*math.dist(a, b), i, k) for _, i, k, x, y in items
              for a, b in zip(x['extra'][k]['anchor'], y['extra'][k]['anchor'], strict=True)))
        return
    for j, label in enumerate(METRICS):
        print('Worst increase', label, max((y['pieces'][k][j]-x['pieces'][k][j], n, i, k)
              for n, i, k, x, y in items))
    print('Worst edge increase mm', max((abs(y['extra'][k]['slide'])-abs(x['extra'][k]['slide']), n, i, k)
          for n, i, k, x, y in items if k.startswith('Knife')))
    full = set(clips) == ACTIONS
    expected = [[3441, 469, 50], [3440, 469, 50]] if full else [[866, 91, 50]]*2
    changes = {(name, i, key, j, x['pieces'][key][j], y['pieces'][key][j])
               for name, i, key, x, y in items for j in (4, 5)
               if y['pieces'][key][j] > x['pieces'][key][j]}
    known = {('chr_defeated', 23, 'Knife_pleat018', 5, 0, 1)} if full else set()
    require(changes == known, ('Local regression drift', changes))
    require(totals == expected, 'Archive totals changed')
    require(len(items) == (945 if full else 135), 'Missing cut poses')


def audit(names, live=True, trials=False):
    # Preserve the live check used by watch322.py. CLI recovery defaults to offline.
    code = candidate().encode()
    require(digest(code) == SELECTED and (room/'studio.js').read_bytes() == code, 'Build drift')
    ref.PINS.update({321: (19122, PIN), 322: (19123, SELECTED)})
    for version in (321, 322):
        port, player = ref.PINS[version]
        folder = room.parent / f'rain82cloth{version}'
        for asset, expected in [('studio.js', player), (MODEL, GLB)]:
            local = folder / asset.replace('-astra_fit', '')
            require(digest(local.read_bytes()) == expected, local)
            if live:
                with urlopen(f'http://127.0.0.1:{port}/{asset}', timeout=20) as response:
                    require(digest(response.read()) == expected, (port, asset))
    base = load_sets(321, ['spread', 'checks'])
    require(set(base) == ACTIONS, 'Control scope')
    selected = load_sets(322, names)
    require(set(selected) == ({'chr_pet_s'} if names == ['relative'] else ACTIONS), 'Candidate scope')
    summarize(base, selected)
    if trials:
        try:
            for name, pin in REJECTED.items():
                file = room.parent / f'focus322_{name}' / 'player.js'
                require(digest(file.read_bytes()) == pin, file)
                ref.PINS[322] = (19123, pin)
                clips = load_sets(322, [name])
                require(set(clips) == {'chr_pet_s'}, name)
                print('Rejected', name)
                summarize(base, clips, rejected=True)
        finally:
            ref.PINS[322] = (19123, SELECTED)
    print('Archive verified. Bunching and local regressions remain. No adoption.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sets', nargs='*', default=['relative', 'checks'])
    parser.add_argument('--live', action='store_true', help='Check both running loopback rooms')
    parser.add_argument('--trials', action='store_true', help='Verify rejected squat archives separately')
    args = parser.parse_args()
    audit(args.sets, args.live, args.trials)
