"""Remove the world-down angular drives from the material constraints."""
from cloth212 import ROOT,room as base,digest,wasm97,publish
import sys,shutil

room=ROOT/'rain82cloth213'


def material(code):
    for a,b in [
        (' // Rotate shallow falling segments toward gravity',' // Solve each continuous strip from one sewn edge'),
        (' const strips152=[];', ' const returns=[];'),
        (' const folds=[];\n for(const sheet of sheets)', ' let ready=false; const weave='),
        ('    if(pass<5){\n     if(pass%2)for(let i=folds.length', '    returnEdge();'),
    ]:
        if code.count(a)!=1:
            raise ValueError(a)
        start=code.index(a)
        code=code[:start]+code[code.index(b,start):]
    for a,b in [
        ('returnEdge();bend152();release152();hang152();arc153(pass);',
         'returnEdge();bend152();arc153(pass);'),
        ('   widthAxis.y*=1-.85*smooth26(0,6,r);\n',''),
    ]:
        if code.count(a)!=1:
            raise ValueError(a)
        code=code.replace(a,b)
    return code


def stage():
    if digest(base/'studio.js')!='7def7241df80432dea83fb37a5aa0066f184cfd55513fec900401474f58449e9':
        raise ValueError('212 player drift')
    code=material((base/'studio.js').read_text(encoding='utf8'))
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19013,19014)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
