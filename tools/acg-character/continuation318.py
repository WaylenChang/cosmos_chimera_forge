"""Independent continuation experiment. Compare before selecting a player."""
from pathlib import Path
import sys
import survey318 as first
from survey318 import source,change
room=first.room.parent/'continuation318'
def candidate():
    s=first.candidate()
    s=change(s,'smooth26(.165,.225,radius)','smooth26(.215,.265,radius)')
    s=change(s,' function tangent318(s){',Path(__file__).with_name('retain318.js').read_text()+' function tangent318(s){')
    s=change(s,'   s.start301??=', '   s.states318=[];s.start301??=')
    s=change(s,'   thigh.correct303(active,thigh.intersects);','''   thigh.correct303(active,thigh.intersects);
   for(const s of active)if(!s.ribbon)s.states318.push(state318(s));''')
    s=change(s,'   thigh.recover(surface);','''   if(surface.states318.length&&surface.tension301===0&&thigh.intersects(surface))retain318(surface);
   thigh.recover(surface);''')
    return s
def verify(stage=False):
    source.prior.verify(stage,room,candidate(),19119)
    for name in ['amemori_sumiha.glb','weave.wasm']:
        assert source.digest(room/name)==source.digest(first.room/name)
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
        capture.probe.run(room,19119,out,names)
