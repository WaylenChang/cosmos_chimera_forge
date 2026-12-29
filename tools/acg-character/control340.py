"""Repeat the original Release player without injecting any candidate solver."""
import base64
import io
import json
from PIL import Image
from measure328 import run,read,release


def control(code,probe,out):
    probe=probe.replace("if([0,3,n,30,33,60,63].includes(j)){","{")
    probe=probe.replace("canvas.width=320;canvas.height=320;","canvas.width=renderer.domElement.width;canvas.height=renderer.domElement.height;")
    probe=probe.replace("drawImage(renderer.domElement,0,0,320,320)","drawImage(renderer.domElement,0,0)")
    return code[:code.index(' const result=await ev')]+"""
 for(let i=0;i<2;i++){
    const result=await ev("""+json.dumps(probe)+""");
    fs.writeFileSync(process.env.OUT+'/control'+i+'.json',JSON.stringify(result));
    console.log(process.env.OUT,i,result.summary);
 }
 }
"""+code[code.index(' }finally{ws.close()'):]


if __name__=='__main__':
    release.verify(live=True)
    path=run(False,True,paired=control)
    a,b=[read(path,'control'+str(i)) for i in range(2)]
    release.require(a['snapshots']==b['snapshots'] and len(a['snapshots'])==24,'Control drift')
    for pose,x,y in zip(a['snapshots'],a['images'],b['images'],strict=True):
        if x==y:
            continue
        left,right=[Image.open(io.BytesIO(base64.b64decode(z.split(',')[1]))).convert('RGBA') for z in (x,y)]
        pixels=[(i%left.width,i//left.width,p,q) for i,(p,q) in enumerate(zip(left.get_flattened_data(),right.get_flattened_data(),strict=True)) if p!=q]
        print(pose['clip'],pose['j'],len(pixels),pixels[:5])
