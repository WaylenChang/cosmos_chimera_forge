"""Screen rotations on the captured 207 shell and actual arm triangles."""
from cloth207 import room
from cloth206 import here
from pathlib import Path
import json,subprocess

def screen(tag):
    inputs=room/tag/'result.json'
    src=(here/'surface166.cjs').read_text()
    src=src[:src.index('const totals=[]')]
    src+=(here/'measure173.js').read_text()+(here/'crown208.js').read_text()
    src+=(here/'screen208.cjs').read_text()
    run=subprocess.run(['node','-',inputs],input=src.encode(),check=True,stdout=subprocess.PIPE)
    (room/(tag+'208.json')).write_bytes(run.stdout)


if __name__=='__main__':
    for tag in ['stressShots','bowShots']:
        screen(tag)
