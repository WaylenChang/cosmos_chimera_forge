"""Matched mounted webbing, both faces at both edges, panel contacts and pack toggles."""
from cloth232 import room,base,digest
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess,json,base64,os
here=Path(__file__).parent


def capture(folder, *, continuous=False):
    code=(folder/'mineHold.js').read_text().split(' const results=[],pictures={};')[0]
    source=(here/'contact_cloth86.js').read_text()
    code+=' const clips=[...asset.actualClips],ray=new THREE.Ray(),hit=new V();\n'
    code+=source[source.index(' function tree('):source.index(' function scan(')]
    code+=(here/'rails232.js').read_text()
    if continuous:
        code=code.replace('hits:sample?intersections():null','hits:intersections()')
    runner=(folder/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    with TemporaryDirectory(dir=folder) as path:
        tmp=Path(path)
        (tmp/'measure.cjs').write_text(runner)
        (tmp/'mineHold.js').write_text(code)
        subprocess.run(['node','--check',tmp/'mineHold.js'],check=True)
        subprocess.run(['node',tmp/'measure.cjs','detail'],env={**os.environ,'OUT':'measure'},check=True,timeout=420)
        data=json.loads((tmp/'measure/result.json').read_bytes())
        served=json.loads((tmp/'measure/served.json').read_bytes())
        assert served['studio.js']==digest(folder/'studio.js') and served['amemori_sumiha-astra_fit.glb']==digest(base/'amemori_sumiha.glb')
        assert list(range(24))==[r['j'] for r in data['results']]
        out=folder/'rails232'
        out.mkdir(exist_ok=True)
        for j,photos in data.pop('pictures').items():
            for i,url in enumerate(photos):
                (out/f'{j}_{i}.jpg').write_bytes(base64.b64decode(url.split(',')[1],validate=True))
        data['served']=served
        data['mount']=json.loads((tmp/'measure/mount.json').read_bytes())
        (out/'measure.json').write_text(json.dumps(data,allow_nan=False))
        print([(r['j'],sum(r['hits'].values())) for r in data['results'] if r['hits'] is not None],flush=True)


if __name__=='__main__':
    for f in [room,base]:
        if not (f/'rails232/measure.json').exists():capture(f)
