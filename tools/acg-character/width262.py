"""Replay the extreme transverse errors selected from completed continuous measurements."""
from cloth258 import room,digest
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,subprocess,base64
import numpy as np


def capture(folder=room,reference=None,selection=None,tag="width262",retain=False):
    control=reference or folder
    clips={c['name']:c['rows'] for tag in ('challenge','faces') for c in json.loads((control/tag/'result.json').read_bytes())}
    chosen={}
    for name,rows in clips.items():
        indices={max(range(len(rows)),key=lambda i:max(abs(p[k]) for p in rows[i]['strain'])) for k in (0,1)}
        peak=max(abs(y) for i in indices for p in rows[i]['strain'] for y in p[:2])
        if peak>30:chosen[name]=sorted(indices)
    if selection is not None:chosen=selection
    assert chosen
    js=(folder/'surface.js').read_text()
    js=js.replace('["chr_run","chr_atk_sling_whirl","chr_interact_pickup"]',json.dumps(list(chosen))).replace('{chr_run:[0,1,2,5,21,22,23],chr_atk_sling_whirl:[2,18],chr_interact_pickup:[19]}',json.dumps(chosen))
    js=js.replace("shot('world',3.14)","shot('world',3.14),shot('Right'),shot('Left')")
    ref=(folder/'mineHold.js').read_text()
    js=js.replace('  function shot(',ref[ref.index(' function probe('):ref.index(' const bind=panels.map')]+ '  function shot(')
    runner=(folder/'surface.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    out=folder/tag
    with TemporaryDirectory(dir=folder) as tmp:
        d=Path(tmp)
        (d/'surface.js').write_text(js)
        (d/'capture.cjs').write_text(runner)
        subprocess.run(['node',d/'capture.cjs','detail'],env={**os.environ,'OUT':'sample','FAST':'1'},check=True,timeout=600)
        sample=d/'sample'
        served=json.loads((sample/'served.json').read_bytes())
        assert served['studio.js']==digest(folder/'studio.js')
        assert served['amemori_sumiha-astra_fit.glb']==json.loads((control/'challenge/served.json').read_bytes())['amemori_sumiha-astra_fit.glb']
        assert json.loads((sample/'mount.json').read_bytes())==json.loads((control/'challenge/mount.json').read_bytes())
        data=json.loads((sample/'result.json').read_bytes())
        assert set(data['summary'])=={f'{k}_{j}' for k,ids in chosen.items() for j in ids}
        summary={}
        for s in data['results']:
            summary[s['motion']]=[]
            name,j=s['motion'].rsplit('_',1)
            for panel,cut,expected in zip(s['panels'],s['source'],clips[name][int(j)]['strain'],strict=True):
                def lengths(pts):
                    x=np.array(pts).reshape(-1,3)[:2337].reshape(41,57,3)
                    return np.linalg.norm(np.diff(x,axis=1),axis=-1).sum(axis=1)*1000
                e=lengths(panel['points'])-lengths(cut)
                summary[s['motion']].append([float(e.min()),float(e.max())])
                if reference is None:assert np.max(abs(np.array([e.min(),e.max()])-expected[:2]))<.001,(s['motion'],e.min(),e.max(),expected[:2])
        out.mkdir(exist_ok=True)
        for s in data['results']:
            for i,p in enumerate(s.pop('pictures')):
                (out/f"{s['motion']}_{i}.jpg").write_bytes(base64.b64decode(p.split(',')[1],validate=True))
        (out/'served.json').write_bytes((sample/'served.json').read_bytes())
        (out/'rows.json').write_text(json.dumps(summary,allow_nan=False))
        if reference is not None and not retain:return
        (out/'result.json').write_text(json.dumps(data,separators=(',',':')))
        subprocess.run(['compact.exe','/C','/Q',out/'result.json'],check=True)


if __name__=='__main__':
    capture()
