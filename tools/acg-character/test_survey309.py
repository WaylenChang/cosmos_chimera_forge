"""Check a mounted reset against 307 before starting full coverage."""
from survey309 import *
from tempfile import TemporaryDirectory
from paired309 import baseline
from PIL import Image
import os,subprocess

def test():
    verify()
    with TemporaryDirectory(dir=room) as tmp:
        d=Path(tmp)
        runner0=runner().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
        runner0=change(runner0,"const count=await ev('asset.actualClips.size');","const count=1;")
        (d/'check.cjs').write_text(runner0)
        (d/'coverage.js').write_text(change(probe(),'  for(const t of times){','  times.length=1;for(const t of times){'))
        subprocess.run(['node',d/'check.cjs','detail'],env={**os.environ,'CONTINUOUS':'1','OUT':'check'},check=True,timeout=240)
        job=d/'check'
        for f,x in inputs().items():assert json.loads((job/f).read_bytes())==x
        c,=json.loads((job/'result.json').read_bytes())
        a=baseline()[0]['rows'][0]
        b=c['rows'][0]
        for k in ['strain','panels','waist','bottoms','hits','assemblies','webbing']:
            if a[k]!=b[k]:raise ValueError(k)
        with Image.open(job/'0.jpg') as im:
            assert im.size==(1440,864)
            for k in range(3):
                x=im.crop((0,288*k,288,288*(k+1)))
                assert x.convert('L').getextrema()[1]>150
        p=PieceProgress()
        assert '0.jpg' in p.update(job) and p.frames==1 and p.clips==1
        print(c['name'],p.entries[0][-1],len(b['pieces']),'verified')
if __name__=='__main__':test()
