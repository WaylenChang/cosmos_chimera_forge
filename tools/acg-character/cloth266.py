"""Permit frictional release within the elastic range of each sewn panel."""
from cloth265 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change
from cloth262 import room as shoulder
from check236 import check
import sys,shutil
room=ROOT/'rain82cloth266'


def material(code):
    code=change(code,'  const peak=[0,0],tension=[0,0];','  const peak=[0,0],tension=[0,0],strain=[0,0];')
    code=change(code,'    const excess=length-widths201[f][r];','''    const excess=length-widths201[f][r];
    strain[f]=Math.max(strain[f],Math.abs(excess)/widths201[f][r]);''')
    code=change(code,'return {load,energy,peak,tension,hem,shortening,hits,residual:', 'return {load,energy,peak,tension,strain,hem,shortening,hits,residual:')
    marker=' function contact201(){'
    code=change(code,marker,""" // The same elastic threshold that initiates sliding bounds any
 // strain transferred to the other face. Keep loaded faces protected.
 function release266(next,prior){
  if(next.hits||next.load>=prior.load||next.energy>=prior.energy)return false;
  if(Math.max(...next.peak)>=Math.max(...prior.peak))return false;
  if(next.shortening>Math.max(.04,prior.shortening))return false;
  return next.strain.every((s,f)=>s<=.04||(
    s<=prior.strain[f]&&next.peak[f]<=prior.peak[f]&&next.tension[f]<=prior.tension[f]));
 }
"""+marker)
    code=change(code,'slide.energy<stick.energy&&bounded215(slide,stick)','slide.energy<stick.energy&&(bounded215(slide,stick)||release266(slide,stick))')
    return change(code,'trial.load>=best.load||trial.hem>best.hem||!bounded215(trial,best)', 'trial.load>=best.load||((trial.hem>best.hem||!bounded215(trial,best))&&!release266(trial,best))')


def stage():
    assert digest(base/'studio.js')=='45a0db600b6d1e55c5b2f007396735053254a535d81e7abc060d8c073b767235'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19065,19066)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        for f in (base,room):
            check(f,shoulder,'bend266',3,diagnostic=True,output='bend266.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
