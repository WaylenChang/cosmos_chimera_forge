"""Serve or verify the continuous audit sibling. Keep the 1229 control immutable."""
import argparse
import json
import shutil
import subprocess
from urllib.request import urlopen

import duo1229 as base
from check_collar_handoff import BASE, ROLES, require
from free_motion1229 import replace_once
import fast_roen1230
import grid1230
import roen1230
import yeh1230


TARGET = BASE / 'seat81cDuo1230pack'
PORT = 19856
CONTROL = '3a031961181ff924fd332669efc3289d5056510ba5a208d2f35032b14361196b'
AUDIT = BASE / 'review1230'


def revision(source):
    source = yeh1230.revise(source)
    source = roen1230.revise(source)
    source = fast_roen1230.revise(source)
    source = grid1230.revise(source)
    require(source.count('洛恩與葉 · 1229') == 2, 'unexpected 1229 labels')
    return source.replace('洛恩與葉 · 1229', '洛恩與葉 · 連續檢查 1230')


def check(build=False, live=False):
    base.run()
    original = (base.TARGET / 'studio.js').read_bytes()
    require(base.digest(original) == CONTROL, 'Unexpected control')
    player = revision(original.decode('utf8')).encode()
    subprocess.run(['node','--check'], input=player, check=True)
    runner = replace_once((base.TARGET / 'verify.cjs').read_text(encoding='utf8'),
                          '127.0.0.1:19853/', '127.0.0.1:19856/').encode()
    assets = {'stage.json': json.dumps({'port': PORT}).encode(), 'verify.cjs': runner}
    if build and not TARGET.exists():
        TARGET.mkdir()
        for role in ROLES:
            shutil.copyfile(base.TARGET / (role+'.glb'), TARGET / (role+'.glb'))
        for name, data in assets.items():
            (TARGET / name).write_bytes(data)
        (TARGET / 'studio.js').write_bytes(player)
        (TARGET / 'generated.sha256').write_text(base.digest(player), encoding='ascii')
    for name, expected in assets.items():
        require((TARGET / name).read_bytes() == expected, 'Asset drift '+name)
    path = TARGET / 'studio.js'
    receipt = TARGET / 'generated.sha256'
    digest = base.digest(path.read_bytes())
    require(digest == receipt.read_text(encoding='ascii'), 'Unrecognized player')
    if build and base.digest(player) != digest:
        require(not (AUDIT / 'active.lock').exists(), 'Active test in progress')
        archive = TARGET / ('trial-'+digest+'.js')
        if not archive.exists():
            shutil.copyfile(path, archive)
        temp = path.with_suffix('.pending')
        temp.write_bytes(player)
        temp.replace(path)
        receipt.write_text(base.digest(player), encoding='ascii')
    require(path.read_bytes() == player, 'Rebuild in the sibling first')
    pins = {'studio.js':base.digest(player)}
    for role in ROLES:
        name = role+'.glb'
        expected = base.digest((base.TARGET / name).read_bytes())
        require(base.digest((TARGET / name).read_bytes()) == expected, name)
        pins[role+'-astra_fit.glb'] = expected
    if live:
        root = f'http://127.0.0.1:{PORT}/'
        with urlopen(root, timeout=15) as response:
            require(response.url == root+'character-skill-demo.html?character=chr_protagonist_yeh_chengxi&version=local:chr_protagonist_yeh_chengxi:astra_fit', 'Room mismatch')
        for name, expected in json.loads((base.RESOURCES/'review/served.json').read_bytes()).items():
            if name.endswith('.bin') or name=='original.json':
                pins[name] = expected
        for name, expected in pins.items():
            with urlopen(root+name, timeout=30) as response:
                require(base.digest(response.read()) == expected, name)
    print('Verified',PORT,pins['studio.js'],flush=True)
    return pins['studio.js']


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    mode = args.add_mutually_exclusive_group()
    for key in ('serve','build','live'):
        mode.add_argument('--'+key,action='store_true')
    opts = args.parse_args()
    check(opts.build,opts.live)
    if opts.serve:
        with base.room(TARGET) as server:
            for path in [*base.RESOURCES.glob('*.bin'),base.RESOURCES/'original.json']:
                server.room_overrides['/'+path.name] = path
            server.serve_forever()
