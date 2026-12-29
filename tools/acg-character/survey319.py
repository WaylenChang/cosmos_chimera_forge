"""319 is derived exclusively from the pinned continuation318 player."""
from pathlib import Path
import sys
import continuation318 as base
from continuation318 import source,change
from resume_cut318 import PIN
room=base.room.parent/'rain82cloth319'
def candidate():
    base.verify()
    if source.digest(base.room/'studio.js')!=PIN:raise ValueError('Wrong 318')
    s=base.candidate()
    def patch(a,b):
        nonlocal s
        s=change(s,a,b)
    patch('     const length=delta.length();\n     if(length>reach)q.x.copy(q.target).addScaledVector(delta,reach/length);','''     // Vertical freedom follows actual body load and support velocity.
     const lift=columns>3?Math.min(1,Math.abs(q.end.y-q.start.y)/.065+(q.loaded318?1:0)):0;
     const travel=reach+.085*lift*q.r/rows;
     const length=lift?Math.hypot(delta.x,delta.z,delta.y*reach/travel):delta.length();
     if(length>reach)q.x.copy(q.target).addScaledVector(delta,reach/length);''')
    patch(' function tangent318(s){',Path(__file__).with_name('route319.js').read_text()+' function tangent318(s){')
    patch('  let active=panels;','  routes319(view,panels);\n  let active=panels;')
    patch('    pos[z]=s.world[i];prev[z]=s.world[i-s.width];pitch[z]=s.length[i];','''    pos[z]=s.world[i];prev[z]=s.world[i-s.width];pitch[z]=s.length[i];
    if(s.route319)bend319(s,i,pos[z],prev[z],pitch[z]);''')
    return s
def verify(build=False):
    code=candidate()
    if build and not room.exists():source.prior.verify(True,room,code,19120)
    source.prior.verify(False,room,code,19120)
    for name in ['amemori_sumiha.glb','weave.wasm']:
        if source.digest(room/name)!=source.digest(base.room/name):raise ValueError(name)
    print(source.digest(room/'studio.js'),flush=True)
if __name__=='__main__':
    if '--serve' in sys.argv:
        verify('--build' in sys.argv)
        source.wasm97.DST=room
        source.wasm97.serve()
    else:
        import focus318 as capture
        out,*names=sys.argv[1:]
        if not names or not set(names)<=set().union(*capture.groups.values()):raise ValueError(names)
        verify()
        capture.probe.source.probe=capture.instrument
        capture.probe.run(room,19120,out,names)
