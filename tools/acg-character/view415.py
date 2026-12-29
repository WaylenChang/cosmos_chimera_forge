"""Matched full-canvas captures and independent geometry hashes. No live timing."""
import base64
import json
import sys
from measure328 import run, read
import stage415 as stage


def shot(room,plan):
    def script(code,probe,out):
        expression = probe[:probe.index(" const plan=")] + ' const plan='+json.dumps(plan)+';\n' + probe[probe.index(" const snapshots="):]
        expression = expression.replace("if([0,3,n,30,33,60,63].includes(j)){", "if([0,4,8,15,24,n].includes(j)){")
        a=expression.index('     const canvas=')
        b=expression.index("     images.push",a)
        expression=expression[:a]+"     const canvas=renderer.domElement;\n"+expression[b:]
        expression=expression.replace("const geometry=[];", "const geometry=[];").replace("geometry.push([m.name", """if(!a.position.array.every(Number.isFinite)||a.normal&&!a.normal.array.every(Number.isFinite))throw Error('Invalid '+m.name);
   geometry.push([m.name""")
        return code.replace(json.dumps(probe),json.dumps(expression))
    folder=run(True,True,room,False,script)
    record=read(folder,"result")
    for (snap,img) in zip([s for s in record['snapshots'] if s['j'] in [0,4,8,15,24,dict(plan)[s['clip'][4:]]]],record['images'],strict=True):
        (folder/(snap["clip"]+'-'+str(snap['j'])+'.png')).write_bytes(base64.b64decode(img.split(',')[1]))
    print(folder,flush=True)
    return folder

if __name__=="__main__":
    for ver in sys.argv[1:] or ['415']:
        shot(stage.release.BASE/('perf'+ver),[['pet_s',8],['climb_move',15]])
