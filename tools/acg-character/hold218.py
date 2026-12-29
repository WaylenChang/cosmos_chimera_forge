"""Evaluate a shear-compliant material on the mounted 155 hold in temporary storage."""
from cloth217 import ROOT,room,publish,digest,wasm97
from probe214 import change
from hold213 import measure,read,control
from tempfile import TemporaryDirectory
from pathlib import Path
import sys,subprocess,time,os,json,base64,socket


def candidate(code):
    code=change(code,'links.push({a,b,len,gain:amount/(a.pin||b.pin?1:2)});','''// Let the coarse lattice wrinkle under weft compression and shear.
   const stiffness=r!==j&&c!==k?.2:1;
   links.push({a,b,len,compression:c!==k?.1:1,gain:stiffness*amount/(a.pin||b.pin?1:2)});''')
    return change(code,'   widthAxis.subVectors(sheets[0][0][c].x,sheets[1][0][c].x);','   widthAxis.copy(d);')


def trial(material=candidate,dest=room/'probe218',port=19019):
    if not os.environ.get('ROOM_CDP_PORT'):raise RuntimeError('Reuse the current viewer')
    with TemporaryDirectory(dir=ROOT,prefix='hold218-') as path:
        folder=Path(path)
        publish(room,folder,material((room/'studio.js').read_text(encoding='utf8')),19018,port)
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),path],stderr=subprocess.DEVNULL)
        try:
            for _ in range(80):
                if proc.poll()!=None:raise RuntimeError('Server exited')
                try:
                    with socket.create_connection(('127.0.0.1',port),.2):break
                except OSError:time.sleep(.1)
            (folder/'surface.cjs').write_text((room/'surface.cjs').read_text().replace('19018/',f'{port}/'))
            subprocess.run(['node',folder/'surface.cjs','detail'],env={**os.environ,'OUT':'hold'},check=True,timeout=400)
            served=json.loads((folder/'hold/served.json').read_bytes())
            assert served['studio.js']==digest(folder/'studio.js') and served['amemori_sumiha-astra_fit.glb']==digest(control/'amemori_sumiha.glb')
            data=json.loads((folder/'hold/result.json').read_bytes())
            result=measure(data,read(control))
            dest.mkdir(exist_ok=True)
            for j in (15,18,20,24,34,60):
                for k in (0,1,2,7,11):
                    (dest/f'{j}_{k}.jpg').write_bytes(base64.b64decode(data['pictures'][str(j)][k].split(',')[1],validate=True))
            (dest/'hold.json').write_text(json.dumps(dict(served=served,result=result),allow_nan=False))
            print(result['steps'][-1]['angle'],result['hitSteps'],result['maxLengthError'],result['endMotion'],result['peakRise'])
            return result
        finally:
            proc.terminate()
            proc.wait(timeout=10)


if __name__=='__main__':
    if len(sys.argv)==2:
        wasm97.DST=Path(sys.argv[1])
        wasm97.serve()
    else:trial()
