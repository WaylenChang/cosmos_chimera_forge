"""Isolate the walk 1 native pixel without changing the normal player."""
from measure328 import run, read
from paired329 import paired
from perf338 import room, release
import base64
import io
from PIL import Image


def repeat(code,probe,out):
    probe=probe.replace("['climb_move',12],['run',6],['walk',3]","['walk',2]")
    probe=probe.replace('geometry.push([m.name,', '''geometry.push([m.name,
       hash(Float64Array.from(m.matrixWorld.elements)),
       m.skeleton&&hash(m.skeleton.boneMatrices),
       m.morphTargetInfluences&&hash(Float64Array.from(m.morphTargetInfluences)),''')
    probe=probe.replace('snapshots.push({clip:', '''snapshots.push({camera:[...v.camera.matrixWorld.elements,...v.camera.projectionMatrix.elements],clip:''')
    code=paired(code,probe,out,True)
    return code.replace('for(const baseline of [true,false]){',
        'for(const [round,baseline] of [true,true,false,false,true].entries()){').replace(
        "(baseline?'base':'result')","('walk'+round)")


if __name__=='__main__':
    path=run(True,True,room,True,repeat)
    ref=read(path,'walk0')
    for i in range(5):
        trial=read(path,'walk'+str(i))
        release.require(ref['snapshots']==trial['snapshots'],'Render inputs differ')
        frames=[]
        for a,b in zip(ref['images'],trial['images'],strict=True):
            x,y=[Image.open(io.BytesIO(base64.b64decode(z.split(',')[1]))).convert('RGBA') for z in (a,b)]
            frames.append((y.getpixel((266,202)),sum(p!=q for p,q in zip(x.get_flattened_data(),y.get_flattened_data()))))
        print(i,frames)
