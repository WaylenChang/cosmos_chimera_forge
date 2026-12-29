"""Screen warp-preserving bends on the captured 210 shell and actual arm triangles."""
from cloth210 import room
from cloth206 import here
from pathlib import Path
import json,subprocess

def screen(tag):
    inputs=room/tag/'result.json'
    src=(here/'surface166.cjs').read_text()
    src=src[:src.index('const totals=[]')]
    src+=(here/'measure173.js').read_text()+(here/'fold212.js').read_text()
    src+=(here/'screen211.cjs').read_text().replace('fold211','fold212')
    run=subprocess.run(['node','-',inputs],input=src.encode(),check=True,stdout=subprocess.PIPE)
    (room/(tag+'212.json')).write_bytes(run.stdout)


if __name__=='__main__':
    for tag in ['bowShots']:
        screen(tag)
