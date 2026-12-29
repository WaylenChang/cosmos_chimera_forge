"""Compare mounted high-load poses with the same wardrobe and camera."""
from cloth284 import room,base,shoulder,digest
from width262 import capture
from contextlib import ExitStack
import json

def record(folder):
    port=json.loads((folder/'stage.json').read_bytes())['port']
    with ExitStack() as cleanup:
        for name in ['surface.cjs','surface.js']:
            path=folder/name
            blob=(shoulder/name).read_bytes().replace(b'19062/',f'{port}/'.encode()) if name.endswith('.cjs') else (shoulder/name).read_bytes()
            if path.exists():
                assert path.read_bytes()==blob
            else:
                with path.open('xb') as f:f.write(blob)
                cleanup.callback(path.unlink)
        capture(folder,reference=shoulder,selection={'chr_atk_bow_cone':[18,19,20],'chr_run':[0,1]},tag='load284')

if __name__=='__main__':
    for f in (room,base):
        record(f)
