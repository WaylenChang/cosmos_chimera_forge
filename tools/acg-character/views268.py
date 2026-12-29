"""Compare mounted results at matched support phases without retaining duplicate geometry."""
from cloth268 import room,base,shoulder
from width262 import capture
from pathlib import Path
from tempfile import TemporaryDirectory
import json


def record(folder):
    port=json.loads((folder/'stage.json').read_bytes())['port']
    runner=(shoulder/'surface.cjs').read_text().replace('19062/',f'{port}/')
    assert f'{port}/' in runner
    files=[folder/'surface.cjs',folder/'surface.js']
    assert not any(f.exists() for f in files)
    try:
        files[0].write_text(runner)
        files[1].write_bytes((shoulder/'surface.js').read_bytes())
        capture(folder,reference=shoulder,selection={'chr_atk_bow_cone':[18,19,20]},tag='views268')
    finally:
        for path in files:path.unlink(missing_ok=True)


if __name__=='__main__':
    for folder in [room,base]:
        record(folder)
