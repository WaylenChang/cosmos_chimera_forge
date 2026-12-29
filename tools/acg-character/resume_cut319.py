"""Verify both selected builds and raw samples without staging, replay or report writes."""
import hashlib
import json
import argparse
from collections import Counter
from urllib.request import urlopen

from report319 import collect, ref, root
from resume_cloth312 import GLB, MODEL, require
from resume_cut318 import PIN as PARENT
import survey319

PIN = '41436e05f59ea89c40f631e7ff1d33d126d1e0d72963d88047a882ee7d735522'
SETS = ['drape', 'bend', 'fall']


def check_row(row):
    pieces = row['pieces'].keys()
    trace = row['trace']
    require(trace.keys() == pieces, 'Incomplete stage trace')
    hits = dict(row['thighs'])
    require(len(hits) == len(row['thighs']) and hits.keys() <= pieces, 'Unknown or duplicate cut')
    for key, counts in trace.items():
        require(len(counts) >= 4 and all(type(n) is int and n >= 0 for n in counts), key)
        require(counts[-1] == len(hits.get(key, [])), (key, 'final skinned count mismatch'))


def compare(before, after):
    require((before['id'], before['duration'], before['advanced']) ==
            (after['id'], after['duration'], after['advanced']), 'Clip mismatch')
    for a, b in zip(before['rows'], after['rows'], strict=True):
        require((a['step'], a['t'], a['pieces'].keys()) ==
                (b['step'], b['t'], b['pieces'].keys()), 'Unmatched step or cut')
        check_row(a)
        check_row(b)
        left, right = ref.contacts(a), ref.contacts(b)
        yield a, b, (left-right).total(), (right-left).total()


def audit(live=False):
    survey319.verify()
    folder = survey319.room
    manifest = json.loads((folder/'focused319.json').read_bytes())
    require(manifest['sets'] == SETS and manifest['player'] == PIN, 'Wrong 319 selection')
    for path, port, player in [(survey319.base.room, 19119, PARENT), (folder, 19120, PIN)]:
        for file, pin in [('studio.js', player), (MODEL, GLB)]:
            local = path / file.replace('-astra_fit', '')
            require(hashlib.sha256(local.read_bytes()).hexdigest() == pin, local)
            if live:
                with urlopen(f'http://127.0.0.1:{port}/{file}', timeout=15) as response:
                    require(hashlib.sha256(response.read()).hexdigest() == pin, (port, file))
    clips = collect(SETS)
    require(set(clips) == {'chr_pet_s','chr_defeated','chr_getup','chr_dodge_miss'}, 'Scope')
    totals = [[0]*3 for _ in range(2)]
    poses = advanced = lost = added = 0
    remaining = Counter()
    for name, (before, after, _, _, digest) in clips.items():
        require(digest == PIN, name)
        advanced += after['advanced']
        for a,b,removed,new in compare(before, after):
            poses += 1
            lost += removed
            added += new
            for h,row in enumerate((a,b)):
                for j,value in enumerate(ref.metrics(row)[:3]):
                    totals[h][j] += value
            for key,hits in b['thighs']:
                remaining[name,b['step'],key] += len(hits)
            if name == 'chr_pet_s':
                print(name, b['step'], '018 trace', b['trace']['Knife_pleat018'],
                      'reverse/opposed/thigh', ref.metrics(a)[:3], '->', ref.metrics(b)[:3])
    require((poses, advanced, lost, added) == (21,153,4519,0), (poses,advanced,lost,added))
    require(remaining == Counter({('chr_pet_s',i,'Prayer_slip'):n
                                 for i,n in [(39,18),(40,20),(41,12)]}), remaining)
    require(totals == [[3479,1295,4569],[5404,1446,50]] and manifest['counts'] == totals[1], totals)
    print(poses, 'poses', advanced, 'ticks', totals, 'removed', lost, 'added', added)
    print('Remaining', dict(remaining))
    print('Evidence verified. Orientation and outer strain regressed. No adoption.')


def compare_trials():
    """Read each build independently. Never combine rows from different players."""
    seen = set()
    print('trial | player | reverse opposed thigh | outer extension mm | seconds')
    for suffix in ('slow', 'drape', 'arc', 'fold'):
        folder = root / ('focus319_' + suffix)
        require((folder / 'player.js').is_file(), folder)
        clips = collect([suffix])
        require(set(clips) == {'chr_pet_s'}, suffix)
        before, after, _, _, digest = clips['chr_pet_s']
        require(digest not in seen and (suffix == 'drape') == (digest == PIN), digest)
        seen.add(digest)
        rows = [b for _,b,_,_ in compare(before, after)]
        counts = [sum(ref.metrics(r)[j] for r in rows) for j in range(3)]
        peak = max(r['extension']['Over skirt'] for r in rows)
        elapsed = json.loads((folder / 'timing.json').read_bytes())['seconds']
        print(suffix, digest[:12], *counts, round(peak, 4), round(elapsed, 2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='Check both existing loopback rooms')
    parser.add_argument('--trials', action='store_true', help='Also compare archived squat trials')
    args = parser.parse_args()
    audit(args.live)
    if args.trials:
        compare_trials()
