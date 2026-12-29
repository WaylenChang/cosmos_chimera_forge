"""Bound transferred stress by the same normalized threshold that triggers slip."""
from cloth285 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
import shutil,sys
room=ROOT/'rain82cloth286'


def material(code):
    code=change(code,'  const peak=[0,0],tension=[0,0];','  const peak=[0,0],tension=[0,0],stretch286=[0,0];')
    code=change(code,'    const excess=length-widths201[f][r];','''    const excess=length-widths201[f][r];
    stretch286[f]=Math.max(stretch286[f],Math.abs(excess)/widths201[f][r]);''')
    code=change(code,'return {load,energy,peak,tension,hem,shortening,hits,residual:', 'return {load,energy,peak,tension,stretch286,hem,shortening,hits,residual:')
    return change(code,'after.energy<before.energy&&bounded215(after,before,.00008)&&','''after.energy<before.energy&&
     Math.max(...after.peak)<Math.max(...before.peak)&&
     after.stretch286.every((s,i)=>s<=Math.max(.04,before.stretch286[i]))&&''')


def stage():
    assert digest(base/'studio.js')=='d6ca207ee67cb78c1dcdd7173181c08a49c7079fe332bea0868b99215ea9c450'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19085,19086)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
