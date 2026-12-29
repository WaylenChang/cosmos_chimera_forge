"""Matched 392, 405 and 406 live trials in one dedicated browser."""
import math
import statistics

from audit332 import live_rate
from measure328 import read, report, run
from measure342 import validate_live
from perf328 import release

ORDER = (392, 405, 406, 406, 405, 392)
CONTROL = {392: 'live1798175080782017600', 405: 'live1798176544459043400',
           406: 'live1798176731583788900'}


def preflight(version):
    room = release.BASE / f'perf{version}'
    manifest = release.MANIFEST['inputs'].copy()
    ref = read(room / CONTROL[version], 'served')
    release.require(ref['amemori_sumiha-astra_fit.glb'] == manifest['amemori_sumiha.glb'], 'Model drift')
    manifest['studio.js'] = ref['studio.js']
    port = version + 18810
    verify = release.replace_once((release.DEST / 'verify.cjs').read_bytes(), ':19136/', f':{port}/')
    release.require((room / 'verify.cjs').read_bytes() == verify, 'Probe drift')
    manifest['verify.cjs'] = release.sha256(verify).hexdigest()
    release.amemori_room.verify(room, True, {'inputs': manifest, 'generated': {}},
                               f'http://127.0.0.1:{port}', release.ENTRY)
    return room


def score(folder, cameras):
    report([folder])
    room = folder.parent
    data = read(folder, 'result')
    marks = data['marks']
    release.require(read(folder, 'mount') == read(release.BASE/'perf405'/CONTROL[405], 'mount'), 'Mount drift')
    release.require(marks[0]['steps'] == 96, 'Warmup mismatch')
    for m in marks:
        eye = m['eye']
        old = cameras.setdefault(m['steps'], (m['t'], eye))
        release.require(len(eye) == 9 and abs(old[0]-m['t']) < 1e-8 and
                        all(abs(x-y)<1e-7 for x,y in zip(old[1], eye, strict=True)), 'Camera drift')
    for key in ('strip','panel','ring'):
        release.require(data[key]['jobs']>0 and not data[key]['fallback'], key)
    validate_live(room, marks)
    dt = sorted(b['now']-a['now'] for a,b in zip(marks, marks[1:]))
    return dict(version=int(room.name[4:]), receipt=folder.name, count=len(dt),
                median=statistics.median(dt), p95=dt[math.ceil(.95*len(dt))-1], worst=max(dt),
                start=marks[0]['debt'], end=marks[-1]['debt'], **live_rate(marks))


def main():
    from watch407 import publish
    publish('407 · 驗證模型、播放器及動作檔案', [])
    release.verify(live=True)
    rooms = {v: preflight(v) for v in CONTROL}
    results, cameras = [], {}
    for i,v in enumerate(ORDER,1):
        publish(f'407 · 第 {i} / {len(ORDER)} 輪 · {v} 攀爬測試', results)
        folder = run(True, False, rooms[v], True)
        results.append(score(folder,cameras))
        publish(f'407 · 第 {i} 輪完成', results)
    for v in CONTROL:
        rows = [r for r in results if r['version']==v]
        print(v,'mean FPS',statistics.mean(r['fps'] for r in rows), 'pass',all(r['passed'] for r in rows))
    publish('407 · 六輪完成', results, done=True)


if __name__ == '__main__':
    main()
