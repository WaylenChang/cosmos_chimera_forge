"""Check saved Chrome measurements separately from fixed-clock render parity."""
import json
from hashlib import sha256
from statistics import mean, median

from fast_fit95 import BASE, PIN

OLD, NEW = (BASE / f'rain82perf{i}' for i in (94, 95))


def read(directory, name):
    return json.loads((directory / (name + '.json')).read_bytes())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_pair(a, b):
    source, candidate = read(a, 'served'), read(b, 'served')
    require(source.pop('studio.js') == PIN, 'Control drift')
    digest = sha256((NEW / 'studio.js').read_bytes()).hexdigest()
    require(candidate.pop('studio.js') == digest and source == candidate, 'Input drift')
    require(read(a, 'mount') == read(b, 'mount') == read(OLD / 'ref95', 'mount'), 'Mount drift')


def compare(a, b, clips):
    check_pair(a, b)
    models = [read(run, 'match')['results'] for run in (a, b)]
    require({r['name'] for r in models[0]} == set(clips), 'Clip drift')
    images = 0
    for x, y in zip(*models, strict=True):
        label = x['name'], x['j']
        require(label == (y['name'], y['j']), label)
        # Attachment order can vary. Compare names and both buffers together.
        require(len(x['meshes']) == 717 and sorted(x['meshes']) == sorted(y['meshes']), label)
        require(x['images'] == y['images'], label)
        images += len(x['images'])
    require(images == 10 * len(clips), 'Missing view')
    print(', '.join(clips), len(models[0]), 'poses,', images, 'matching PNGs')


def timing(directory):
    r = read(directory, 'result')
    require(r['clip'] == 'chr_climb_move' and r['views'] == 1, 'Unexpected playback')
    frames = r['frames']
    dt = sorted(y-x for x, y in zip(frames, frames[1:]))
    require(len(dt) == 60 and len(r['timing']) == 61, 'Timing grid')
    skirt, band = map(mean, zip(*r['timing']))
    print(directory.parent.name, f'{1000/mean(dt):.2f} FPS, median {median(dt):.1f} ms, '
          f'p95 {dt[56]:.1f} ms, max {dt[-1]:.1f} ms, skirt {skirt:.2f} ms, band {band:.2f} ms')
    return r['info']


if __name__ == '__main__':
    check_pair(OLD / 'trial3', NEW / 'trial3')
    require(timing(OLD / 'trial3') == timing(NEW / 'trial3'), 'Draw counts differ')
    compare(OLD / 'ref95', NEW / 'match3', ['chr_climb_idle','chr_climb_move','chr_craft_forge'])
    compare(OLD / 'gait95', NEW / 'gait95', ['chr_walk','chr_run'])
