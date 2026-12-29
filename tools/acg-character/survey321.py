"""Independent 321 study. Keep the measured 320 build intact."""
import sys
from pathlib import Path
import survey320 as base
from survey320 import source,change
from resume_cut320 import PIN
room=base.room.parent/'rain82cloth321'
def candidate():
    original=base.candidate()
    if source.digest(base.room/'studio.js')!=PIN:raise ValueError('320 drift')
    source.prior.verify(False,base.room,original,19121)
    code=change(original,' function unfold320(s){',Path(__file__).with_name('slide321.js').read_text()+' function unfold320(s){')
    return change(code,'unfold320(surface);if(trace)',"""unfold320(surface);
  }
  spread321(panels);
  for(const surface of panels){
   if(trace)""")
if __name__=='__main__':
    code=candidate()
    if sys.argv[1]=='--serve':
        if not room.exists():source.prior.verify(True,room,base.candidate(),19122)
        if (room/'studio.js').read_bytes()!=code.encode():
            source.prior.verify(False,room,base.candidate(),19122)
            (room/'studio.js').write_bytes(code.encode())
    source.prior.verify(False,room,code,19122)
    for n in ['amemori_sumiha.glb','weave.wasm']:
        assert source.digest(room/n)==source.digest(base.room/n)
    print(source.digest(room/'studio.js'),flush=True)
    if sys.argv[1]=='--serve':
        source.wasm97.DST=room
        source.wasm97.serve()
    else:
        import focus318 as capture
        out,*names=sys.argv[1:]
        capture.probe.source.probe=capture.instrument
        capture.probe.run(room,19122,out,names)
