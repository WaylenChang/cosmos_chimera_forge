"""Evaluate the most stable cross-section of sweep 219 with the area-weighted hinges."""
from pose226 import stage,room,base,TemporaryDirectory,Path
from hold218 import trial
from sweep219 import material
import json


def apply(code):
    opt=json.loads((base/'validation219/6/ready.json').read_bytes())
    if opt!=[.7,.6,.5]:
        raise ValueError('Unexpected material parameters')
    return material(code,*opt)


if __name__=='__main__':
    with TemporaryDirectory(dir=room) as path:
        code=apply(stage(Path(path)))
        trial(lambda _:code,base/'probe227',19020)
