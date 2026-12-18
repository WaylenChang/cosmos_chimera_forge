"""Read-only verification of the local articulated Astra 40b handoff. Python 3.11+."""
import argparse
from collections import Counter
import json
import math
import struct

from inspect_static_fitting import (ART, FIT, ROOT, ROLES, digest, exported, inputs,
                                    load, require, review, shared)

RECEIPT = ROOT / 'docs/pipeline/characters/astra40b-evidence.json'
DONOR = ART.parent / 'current/pass40b/amemori_sumiha/candidate/chr_protagonist_amemori_sumiha.glb'
GEAR = {'Collar', 'Headband', 'Monitor', 'Jersey', 'Hood', 'Hood binding'}


def evidence_paths():
    yield DONOR
    yield ROOT / 'character-viewer.js'
    yield ROOT / 'tools/static_room.py'
    yield ROOT / 'tools/character_room.py'
    for name in ('studio.js', 'scan-fitting.js', 'verify-wardrobe.cjs'):
        yield ROOT / 'tools/character-room' / name
    for name in ('build_static_fitting', 'rain_retarget', 'fitting_surface', 'fitting_digits',
                 'fitting_wardrobe', 'audit_articulation', 'audit_roen_neck', 'scan_wardrobe'):
        yield ROOT / 'tools/acg-character' / (name + '.py')
    yield FIT / 'props/tools.json'
    yield FIT / 'wardrobe-owners.json'
    yield FIT / 'roen-neck-fit.json'
    for role in ROLES:
        yield ART / (role + '.seal.json')
        for suffix in ('.glb', '-motion.bin', '-motion.json', '-scan.json', '-cloth-reviewed.json',
                       '-articulation.json', '-world.json', '-flights.json'):
            yield FIT / (role + suffix)
        control = 'pre-roen-neck' if role == 'roen' else 'pre-digit40b'
        yield ART / control / 'fitting' / (role + '-cloth-reviewed.json')
    for suffix in ('.glb', '-scan.json', '-motion.bin', '-motion.json'):
        yield ART / 'pre-roen-neck/fitting' / ('roen' + suffix)


def check_frames(body, ledger):
    require(len(body)==len(ledger)>0, 'Clip count mismatch')
    for c, (name, count, duration) in zip(body, ledger):
        require(c['name']==name and math.isfinite(duration) and duration>0, 'Bad timing '+name)
        require(count==math.ceil(duration*12)+1 and c['frames']==math.ceil(duration*30)+1,
                'Missing samples or endpoint '+name)


def check_neck(data, sha, ledger):
    require(data['sha256']==sha, 'Stale neck scan')
    require(data['actions']==len(ledger) and data['frames']==sum(row[1] for row in ledger),
            'Incomplete neck replay')
    require(set(data['gear'])==GEAR, 'Missing face clearance group')
    require(set(data['shoulderMm'])=={'85','105','125'} and
            all(math.isfinite(n) for n in data['shoulderMm'].values()), 'Missing shoulder station')
    for label, row in data['gear'].items():
        require(0<=row['framesOver1mm']<=data['frames'] and 0<=row['peakRadialMm']<math.inf,
                'Invalid face probe '+label)


def inspect_role(role):
    inputs(role)
    model = exported(FIT / (role+'.glb'))
    require(model['asset']['extras']['rig']=='amemori-40b' and
            model['scenes'][0]['extras'].get('articulatedDigits') is True,
            'Expected articulated Amemori 40b export')
    summary = review(role)
    motion = load(FIT / (role+'-articulation.json'))
    body = load(FIT / (role+'-scan.json'))['clips']
    ledger = load(FIT / (role+'-motion.json'))
    check_frames(body, ledger)
    counts = Counter(j['use'] for j in motion['joints'].values())
    moving = []
    for layer in ('body','dressed'):
        for tip in motion['tips'][layer].values():
            count = sum(t>.1 for t in tip['rangeMm'])
            require(count==tip['movingClips'], 'Inconsistent fingertip counter')
            moving.append(count)
    peak = max((v['max'], c['name'], v['at']) for c in body
               for k,v in c['regions'].items() if k in ('neckL','neckR'))
    lines = [summary, f"  {len(body)} actions, {sum(c['frames'] for c in body)} body samples, "
             f"neck region {peak[0]:.3f}x {peak[1]} {peak[2]:.3f}s",
             f"  {dict(counts)}, moving clips per fingertip {min(moving)} to {max(moving)}"]
    if role=='roen':
        data = load(FIT / 'roen-neck-fit.json')
        check_neck(data['current'], motion['hash'], ledger)
        prior = ART / 'pre-roen-neck/fitting'
        check_neck(data['prior'], digest(prior/'roen.glb'), load(prior/'roen-motion.json'))
        hits = {k:v['framesOver1mm'] for k,v in data['current']['gear'].items()}
        lines.append(f"  shoulder gaps in mm {data['current']['shoulderMm']}, face samples over 1 mm {hits}")
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--candidate', action='store_true', help='Check internal consistency only')
    mode.add_argument('--fingerprint', action='store_true', help='Print hashes for a new receipt to stdout')
    args = parser.parse_args()
    errors, lines = [], []
    for role in ('shared', *ROLES):
        try:
            if role=='shared':
                shared(False)
            else:
                lines.extend(inspect_role(role))
        except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error) as exc:
            errors.append(f'{role}: {exc}')
    if errors:
        raise SystemExit('\n'.join(errors))
    if not args.candidate:
        paths = list(evidence_paths())
        absent = [str(p) for p in paths if not p.is_file()]
        if absent:
            raise SystemExit('Missing evidence: '+'\n'.join(absent))
        current = {p.relative_to(ROOT).as_posix():digest(p) for p in paths}
        if args.fingerprint:
            print(json.dumps(current,indent=2,sort_keys=True))
            return
        saved = load(RECEIPT)
        drift = sorted(k for k in current.keys() | saved.keys() if current.get(k)!=saved.get(k))
        if drift:
            raise SystemExit('40b handoff drift: '+'\n'.join(drift))
    print(*lines,sep='\n')
    print('Candidate consistency only.' if args.candidate else 'Recorded 40b hashes match.')
    print('Live playback, visual approval and adoption require separate evidence.')


if __name__=='__main__':
    main()
