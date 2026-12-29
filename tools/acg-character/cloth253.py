"""Mounted study of balanced transverse tension and compliant corner transport."""
from cloth252 import material as balanced,base,ROOT,digest,wasm97,publish,change
from hold213 import read,control,measure
import sys,os,subprocess,json,base64
from tempfile import TemporaryDirectory
from pathlib import Path
room=ROOT/'rain82cloth253'


def stage():
    room.mkdir(exist_ok=True)
    code=change(balanced(room),'turn163(draw154,.20);','turn163(draw154,0.05);')
    publish(base,room,code,19042,19053)
    assert digest(room/'studio.js')==json.loads((base/'release253_5.json').read_bytes())['player']


def hold(room=room):
    version=room.name[-3:]
    out=room/('hold'+version)
    with TemporaryDirectory(dir=room) as temp:
        d=Path(temp)
        runner=(room/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
        (d/'measure.cjs').write_text(runner)
        probe=(room/'mineHold.js').read_text()
        tape=Path(__file__).with_name('tape254.js').read_text()
        probe=probe.replace('  function shot(',tape+'\n  function shot(')
        probe=probe.replace('   for(const {mesh:m} of v.meshes)if(m.visible&&!pair.some',"""   if((kind==='Left'||kind==='Right')&&results.length===61&&turn===0)(results[60].tape??={})[kind.toLowerCase()]=inspectTape(pair,cam.position);
   for(const {mesh:m} of v.meshes)if(m.visible&&!pair.some""")
        (d/'mineHold.js').write_text(probe)
        subprocess.run(['node',d/'measure.cjs','detail'],env={**os.environ,'OUT':'hold'},check=True,timeout=600)
        served=json.loads((d/'hold/served.json').read_bytes())
        assert served['studio.js']==digest(room/'studio.js') and served['amemori_sumiha-astra_fit.glb']==digest(control/'amemori_sumiha.glb')
        assert (d/'hold/mount.json').read_bytes()==(base/'hold242/mount.json').read_bytes()
        data=json.loads((d/'hold/result.json').read_bytes())
        result=measure(data,read(control))
        out.mkdir(exist_ok=True)
        tape=data['results'][60]['tape']
        assert set(tape)=={'left','right'} and all(len(pair)==2 and all(len(p)==101 for p in pair) for pair in tape.values())
        (out/'tape.json').write_text(json.dumps(dict(served=served,**tape),allow_nan=False))
        for key,photos in data['pictures'].items():
            for i,pic in enumerate(photos):
                dest=out/f'{version}_{key}_{i}.jpg'
                raw=base64.b64decode(pic.split(',')[1],validate=True)
                if dest.exists() and dest.stat().st_nlink>1:
                    if dest.read_bytes()==raw:continue
                    dest.unlink()
                dest.write_bytes(raw)
                assert dest.read_bytes()==raw
        (out/'hold.json').write_text(json.dumps(dict(served=served,result=result),allow_nan=False))
        print(result['steps'][-1]['angle'],result['hitSteps'],result['maxLengthError'],result['endMotion'],result['peakRise'])


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold()
    else:stage()
