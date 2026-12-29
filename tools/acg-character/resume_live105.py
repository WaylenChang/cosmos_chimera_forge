"""Read archived Amemori evidence without launching Chrome, servers or jobs."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import math

from sustain105 import report, score
from sweep106 import PLANS
from verify_fixed96 import BASE, OLD, check_inputs, read, require, verify


def room(version):
    return BASE / f'rain82perf{version}'


def parity(version, name, reference):
    folder=room(version)/name
    with redirect_stdout(StringIO()):
        require(verify(OLD/'ref96',folder)==reference,'Control or mount drift')
    for rate in ('10','30','60'):
        candidate=read(folder,rate)
        source=read(room(99)/'parity99a',rate)
        for field in ('snapshots','images'):
            require(candidate[field]==source[field],f'{version} drift in {field} at {rate} Hz')
    print(f'{version} matched 103 states and 54 scaled PNGs')


def live(version, name, reference):
    folder=room(version)/name
    require(b'preview100' not in (folder.parent/'studio.js').read_bytes(),'Buffered player')
    with redirect_stdout(StringIO()):
        require(report(version,name)==reference,'Unexpected mount')
    result=score(version,read(folder,'timing')['marks'])
    print(f"{version} {name}  {result['fps']:.3f} FPS  {result['hz']:.3f} ticks/s  "
          f"{result['speed']:.4f}x  debt {result['debt']:+.3f} s  "
          f"{'PASS' if result['passed'] else 'BELOW TARGET'}")
    return result


def compare(actual, saved):
    for key in ('fps','hz','speed','debt'):
        require(math.isclose(actual[key],saved[key],abs_tol=1e-9),f'Altered summary: {key}')
    require(actual['passed'] is saved['passed'],'Gate mismatch. Check repeated renders.')


def rejected102(reference):
    """Keep the historical pixel failure as a negative control."""
    folder=room(102)/'check102a'
    require(check_inputs(folder)==reference,'102 mount mismatch')
    drift=[]
    for rate in ('10','30','60'):
        a,b=(read(p,rate) for p in (room(105)/'check105a',folder))
        require(a['snapshots']==b['snapshots'],'Unexpected 102 state drift')
        drift.extend((rate,i) for i,(x,y) in enumerate(zip(a['images'],b['images'],strict=True)) if x!=y)
    require(drift==[('30',6)],f'Unexpected 102 image differences: {drift}')
    print('102 rejected: all sampled states matched but 30 Hz PNG 7 differed.')


def audit():
    reference=check_inputs(OLD/'ref96')
    for v in (99,101,103,104,105):
        parity(v,'parity99a' if v==99 else f'check{v}a',reference)
    rejected102(reference)
    print('100 excluded for buffered playback.')
    for v in (105,104,99):
        live(v,'clock105a',reference)
    root=BASE/'live106'
    events=root/'events.log'
    if not events.exists():
        print('Sweep receipts unavailable. No successor established.')
        return []
    history=events.read_text(encoding='utf8').splitlines()
    last=history[-1]
    for line in history:
        if ' rejected:' in line:
            print('Excluded trial:',line)
    print('Last recorded event (liveness unverified):',last.replace('·','-').replace('×','x'))
    print('Status:',root/'index.html')
    passed=[]
    if (root/'results.json').exists():
        for key,trials in read(root,'results').items():
            v=int(key)
            require(v in PLANS and len(trials)==4,'Unexpected sweep plan')
            stage=read(room(v),'stage')
            require((stage['width'],stage['simd'])==PLANS[v],'Variant settings changed')
            parity(v,'parity',reference)
            for j,version in enumerate((99,v,v,99)):
                compare(live(version,f'sweep{v}_{j}',reference),trials[j])
            if trials[1]['passed'] and trials[2]['passed']:
                passed.append(v)
    if ' PASSED ' in last:
        require(len(passed)==1 and f'Room {passed[0]} ' in last,'Missing accepted trials')
    else:
        require(not passed or ' RUNNING ' in last,'Contradictory terminal event')
        passed=[]
    print('Verified live gate:',passed or 'no confirmed pass')
    return passed


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--require-pass',action='store_true',help='Fail if no sweep candidate passed both timed trials')
    args=parser.parse_args()
    if not audit() and args.require_pass:
        raise SystemExit(1)
