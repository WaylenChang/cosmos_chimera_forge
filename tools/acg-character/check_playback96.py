"""Read-only playback recovery. Run from the project root with Python -B."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from fast_fit95 import BASE, ROOMS, accelerate, build, optimize
from fixed96 import optimize as optimize96
from verify_fixed96 import NEW, measure, read, require

HERE = Path(__file__).resolve().parent


def players():
    folder, digest = ROOMS[92]
    source = (BASE / folder / 'studio.js').read_bytes()
    require(sha256(source).hexdigest() == digest, 'Silk 92 source drift')
    player = source.decode()
    for version, transform in ((93, build), (94, accelerate), (95, optimize)):
        player = transform(player)
        archived = BASE / f'rain82perf{version}' / 'studio.js'
        require(archived.read_bytes() == player.encode(), f'Player {version} drift')
    fixed = optimize96(player) + b'\n;' + (HERE / 'playback96.js').read_bytes()
    require(fixed == (NEW / 'studio.js').read_bytes(), 'Player 96 drift')
    print('Players 93 through 96 reproduced in memory.', flush=True)


def negative_checks():
    for field in ('painted', 'real', 'display'):
        evidence = read(NEW / 'measure96', 'result')
        evidence['summary'][field] += 1
        try:
            measure(evidence, True)
        except ValueError:
            continue
        raise AssertionError(f'Accepted a corrupted {field} summary')
    print('Rejected altered paint, speed and callback summaries.', flush=True)


if __name__ == '__main__':
    players()
    for script in ('test_fast_room.cjs', 'test_skin94.cjs', 'test_fit95.cjs', 'test_clock96.cjs'):
        subprocess.run(['node', HERE / script], check=True)
    for script in ('verify_fit95.py', 'verify_fixed96.py'):
        subprocess.run([sys.executable, '-B', HERE / script], check=True)
    negative_checks()
