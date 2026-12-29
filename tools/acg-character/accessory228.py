"""Measure triangle edges before and after mounted accessory motion at every run step."""
from cloth228 import base,room,digest
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess,json,base64,os,sys

here=Path(__file__).parent


def capture(folder):
    code=(folder/'mineHold.js').read_text().split('  const points=panels.map(q=>probe(q));')[0]
    code=code.replace('chr_mine_pick','chr_run').replace('j<=60','j<=n').replace('Math.min(j,18)*c.duration/n','j*c.duration/n')
    code=code.replace('Math.round(c.duration*30)','Math.ceil(c.duration*30-1e-7)').replace('j*c.duration/n','Math.min(j/30,c.duration)')
    code+=(here/'accessory228.js').read_text()
    runner=(folder/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    with TemporaryDirectory(dir=folder) as path:
        tmp=Path(path)
        (tmp/'measure.cjs').write_text(runner)
        (tmp/'mineHold.js').write_text(code)
        subprocess.run(['node',tmp/'measure.cjs','detail'],env={**os.environ,'OUT':'measure'},check=True,timeout=420)
        data=json.loads((tmp/'measure/result.json').read_bytes())
        served=json.loads((tmp/'measure/served.json').read_bytes())
        assert served['studio.js']==digest(folder/'studio.js') and served['amemori_sumiha-astra_fit.glb']==digest(base/'amemori_sumiha.glb')
        assert len(data['results'])==24 and list(range(24))==[r['j'] for r in data['results']]
        out=folder/'accessory228'
        out.mkdir(exist_ok=True)
        for j,photos in data.pop('pictures').items():
            for i,url in enumerate(photos):
                (out/f'{j}_{i}.jpg').write_bytes(base64.b64decode(url.split(',')[1],validate=True))
        data['served']=served
        data['mount']=json.loads((tmp/'measure/mount.json').read_bytes())
        (out/'measure.json').write_text(json.dumps(data,allow_nan=False))
        for k in data['results'][0]['groups']:
            meshes=[m for r in data['results'] for m in r['meshes'] if m['group']==k]
            if meshes:print(k,len(meshes),*[round(max(m[x] for m in meshes)*1000,3) for x in ['peak','maxStretch','maxShrink']])


if __name__=='__main__':
    for f in [room,base]:
        if not (f/'accessory228/measure.json').exists():capture(f)
