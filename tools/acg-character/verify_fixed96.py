"""Compare identical physical histories. Timed display measurements are separate."""
import argparse
import json
import math
import os
import re
import subprocess
from hashlib import sha256
from pathlib import Path

from fast_fit95 import BASE

HERE = Path(__file__).resolve().parent
OLD, NEW = (BASE / f'rain82perf{i}' for i in (95, 96))


def read(folder, name):
    return json.loads((folder / (name + '.json')).read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def replay(folder, output, live=False):
    # Reuse this version's local mount checks, content pins and isolated CDP tab.
    source = (folder / 'verify.cjs').read_text()
    prefix = source[:source.index(' const result=await ev')]
    suffix = source[source.index(' }finally{ws.close()'):]
    script = HERE / ('live_fixed96.js' if live else 'compare_fixed96.js')
    rates = [30] if live or folder == OLD else [10, 30, 60]
    body = """
 const probe=fs.readFileSync(process.env.PROBE96,'utf8');
 for(const fps of JSON.parse(process.env.RATES96)){
  const result=await ev(probe.replace('FPS96',String(fps)));
  const name=process.env.ONE96==='1'?'result':fps;
  fs.writeFileSync(process.env.OUT+'/'+name+'.json',JSON.stringify(result));
  console.log(result.summary);
 }
 }
"""
    subprocess.run(['node', '-', 'detail'], input=(prefix + body + suffix).encode(),
                   cwd=folder, check=True,
                   env={**os.environ, 'BASE91':'0','DENSE':'1','OUT':output,
                        'PROBE96':str(script),'RATES96':json.dumps(rates),
                        'ONE96':str(int(len(rates)==1))})


def check_inputs(folder):
    pins = read(folder, 'served')
    model = 'amemori_sumiha-astra_fit.glb'
    require(set(pins) == {'studio.js', model}, 'Incomplete input receipt')
    for name, digest in pins.items():
        file = folder.parent / name.replace('-astra_fit', '')
        with file.open('rb') as stream:
            actual = sha256()
            for block in iter(lambda: stream.read(1048576), b''):
                actual.update(block)
        require(actual.hexdigest() == digest, f'Input drift: {file}')
    mount = read(folder, 'mount')
    require(mount['role'] == 'amemori_sumiha' and mount['layer'] == 'dressed'
            and mount['bend'] and mount['outfit']['pack'] == 'original', 'Unexpected mount')
    return pins[model], mount


def verify(reference, test):
    control_inputs = check_inputs(reference)
    require(control_inputs == check_inputs(test), 'Model or outfit mismatch')
    control = read(reference, 'result')
    expected = control['snapshots']
    plan = [('climb_move',66), ('craft_forge',6), ('run',3), ('walk',9), ('climb_move',6)]
    order = [('chr_'+clip, j) for clip,n in plan for j in range(0,n+1,3)]
    require([(x['clip'],x['j']) for x in expected] == order, 'Reference action order')
    require(len(control['images']) == 18, 'Reference coverage')
    for x in expected:
        require(x['clock'] == x['j']/30 and len(x['geometry']) == 717
                and len(x['loads']) == 90 and all(map(math.isfinite,x['loads']))
                and isinstance(x['bones'],int), 'Missing physical evidence')
    require(sum(a['phase']>b['phase'] for a,b in zip(expected[:22],expected[1:23]))==2,
            'Expected two climb wraps')
    require(len(set(control['images']))>10, 'Insufficient render variation')
    for rate in [10,30,60]:
        candidate = read(test,str(rate))
        require(candidate['summary']['fps'] == rate, 'Wrong cadence')
        counts = candidate['summary']['ticks']
        # The 300 ms display stall suppresses two observations, no physics ticks.
        samples = [x for i,x in enumerate(expected) if rate!=10 or i not in (4,5)]
        require(counts==dict(steps=90,initial=5,paints=33 if rate==10 else 95), counts)
        for x,y in zip(samples,candidate['snapshots'],strict=True):
            for field in x:
                require(x[field]==y[field], (rate,x['clip'],x['j'],field))
        require(control['images']==candidate['images'],f'Pixel drift at {rate}')
        print(rate, 'FPS input:', counts, len(samples),'matching states, 18 matching PNGs')
    return control_inputs


def measure(result, fixed):
    marks, summary = result['marks'], result['summary']
    require(len(marks) == 41, 'Expected 40 display intervals')
    intervals = [b['now']-a['now'] for a,b in zip(marks, marks[1:])]
    require(min(intervals) > 0, 'Display time did not advance')
    first, last = marks[0], marks[-1]
    seconds = (last['now']-first['now'])/1000
    speed = (last['t']-first['t'])/seconds
    require(speed > 0 and math.isclose(speed, summary['real']), 'Timeline mismatch')
    callbacks = len(intervals)/seconds
    require(math.isclose(callbacks, summary['display']), 'Callback rate mismatch')
    metrics = f'{callbacks:.2f} callbacks/s, {speed:.3f}x, callback p95 {sorted(intervals)[37]:.1f} ms'
    if fixed:
        for key in ('steps','paints'):
            require(all(b[key]>=a[key] for a,b in zip(marks,marks[1:])), key+' counter reset')
        steps = last['steps']-first['steps']
        paints = (last['paints']-first['paints'])/seconds
        require(math.isclose(steps/30, last['t']-first['t']), 'Time per tick changed')
        require(0 < paints <= callbacks and math.isclose(paints, summary['painted']), 'Paint mismatch')
        require(0 < summary['single'] <= 1/30+1e-6 and summary['resumed'] > summary['replay'],
                'Step or replay failed')
        metrics += (f", {paints:.2f} paints/s, {steps/seconds:.2f} ticks/s,"
                    f" debt {first['debt']:.3f} -> {last['debt']:.3f} s")
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', metavar='NEW_FOLDER')
    args = parser.parse_args()
    if args.replay:
        require(re.fullmatch(r'[A-Za-z0-9_-]+', args.replay), 'Use a simple output name')
        require(all(not (d/(args.replay+s)).exists() for d in (OLD, NEW) for s in ('','_live')),
                'Replay output exists. Choose a new run name.')
        for folder in (OLD, NEW):
            replay(folder, args.replay)
            replay(folder, args.replay+'_live', True)
    control = verify(OLD/(args.replay or 'ref96'), NEW/(args.replay or 'final96'))
    for folder in (OLD, NEW):
        live = folder/(args.replay+'_live' if args.replay else 'measure96')
        require(check_inputs(live) == control, 'Live measurement inputs differ')
        print(folder.name, measure(read(live, 'result'), folder == NEW))
