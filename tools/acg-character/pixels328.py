"""Save every changed pixel as x, y, and signed candidate-minus-reference RGBA."""
import base64
import io
import json
import sys
from pathlib import Path
from PIL import Image
from measure328 import read, release


def compare(left, right):
    a,b = (read(p,'result') for p in (left,right))
    release.require(a['snapshots']==b['snapshots'], 'Trajectory mismatch')
    frames = [s for s in a['snapshots'] if s['j'] in (0,3,12) or
              (s['clip']=='chr_run' and s['j']==6)]
    result = []
    for frame,x,y in zip(frames,a['images'],b['images'],strict=True):
        first,second = [Image.open(io.BytesIO(base64.b64decode(z.split(',')[1]))).convert('RGBA')
                        for z in (x,y)]
        release.require(first.size==second.size==(320,320),'Unexpected image dimensions')
        changes=[]
        for j in range(320):
            for i in range(320):
                p,q = first.getpixel((i,j)),second.getpixel((i,j))
                if p!=q:
                    changes.append([i,j,*[v-u for u,v in zip(p,q)]])
        result.append(dict(clip=frame['clip'],step=frame['j'],pixels=changes))
        print(frame['clip'],frame['j'],len(changes),max((abs(v) for c in changes for v in c[2:]),default=0))
    (right/('delta-'+left.name+'.json')).write_text(json.dumps(result,indent=1))


if __name__=='__main__':
    compare(*map(Path,sys.argv[1:]))
