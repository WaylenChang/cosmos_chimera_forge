"""Check served inputs, unloaded wardrobe, seam samples and review coverage."""
from pathlib import Path
import json
import sys
from hashlib import sha256
from urllib.request import urlopen

from stage_strap76 import check_sources, BASE, ROLES, rain, DEST, model
from verify_fit63 import require

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def check(name, output):
    check_sources()
    root = BASE / name
    port = json.loads((root / 'stage.json').read_bytes())['port']
    run = root / output
    receipt = json.loads((run / 'served.json').read_bytes())
    files = {'studio.js':root / 'studio.js'}
    for role in ROLES:
        filename = role + '.glb'
        files[role + '-astra_fit.glb'] = (rain if filename == model else DEST) / filename
    for key, source in files.items():
        with urlopen(f'http://127.0.0.1:{port}/{key}',timeout=10) as reply:
            require(sha256(reply.read()).hexdigest() == receipt[key] == digest(source),key)
    extended=name.startswith('fit78')
    clips=(92,120,137,94,122) if extended else (92,120,137)
    expected = {(r, s, i) for r in ROLES for s in ('original','alternate') for i in clips}
    count = shots = seams = 0
    for line in (run / 'rows.jsonl').read_text(encoding='utf8').splitlines():
        row = json.loads(line)
        role, style, index = row['role'], row['style'], row['index']
        expected.remove((role, style, index))
        idle = index == 92
        modes = ['body','middle','inner','outer','dressed','bind'] if idle else ['dressed']*4
        require([f['mode'] for f in row['fit']] == modes, 'Layer coverage')
        for f in row['fit']:
            require(f['outfit']['pack']=='off' and 'Shoulder strap' not in f['seen'],'Pack')
            count += 1
            if f['mode']=='dressed':
                if role=='amemori_sumiha':
                    if extended:
                        for part in ('top','under'):
                            shortest,longest,area = f['measure'][part]
                            require(0 < shortest <= longest and area > 0, 'Collapsed return')
                    require({'Inner','Kosode','Collar return top','Collar return under'} <= set(f['seen']), 'Missing facing')
                else:
                    require(f['gap'] is not None and f['gap']<1e-5, 'Seam drift')
                    seams += 1
                    if role=='yeh_chengxi':
                        require(len(f['widths'])==4 and min(f['widths'])>0,'Closed blouse')
            if role=='amemori_sumiha' and f['mode']=='inner':
                require('Inner' in f['seen'] and 'Kosode' not in f['seen'],'Lining isolation')
        for i in range(48 if idle else (12 if extended else 4)):
            path = run / (row['key'] + f'-{i}.jpg')
            require(path.stat().st_size>1200 and path.read_bytes()[-2:]==b'\xff\xd9',str(path))
            shots += 1
    require(not expected, 'Missing runs')
    print(name, count, 'layer/phase records,', shots, 'images,', seams, 'dressed seam samples. Visual assessment separate.')

if __name__ == '__main__':
    check(*sys.argv[1:])
