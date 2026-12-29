"""Build the isolated 320 room from verified 319."""
import sys
from pathlib import Path
import survey319 as base
from survey319 import source,change
room=base.room.parent/'rain82cloth320'
def candidate():
    base.verify()
    if source.digest(base.room/'studio.js')!='41436e05f59ea89c40f631e7ff1d33d126d1e0d72963d88047a882ee7d735522':
        raise ValueError('319 drift')
    code=change(base.candidate(),' function tangent318(s){',Path(__file__).with_name('unfold320.js').read_text()+' function tangent318(s){')
    return change(code,'thigh.recover(surface);if(trace)','thigh.recover(surface);unfold320(surface);if(trace)')
if __name__=='__main__':
    code=candidate()
    if sys.argv[1]=='--serve':
        if not room.exists():source.prior.verify(True,room,base.candidate(),19121)
        if (room/'studio.js').read_bytes()!=code.encode():
            source.prior.verify(False,room,base.candidate(),19121)
            (room/'studio.js').write_bytes(code.encode())
    source.prior.verify(False,room,code,19121)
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
        capture.probe.run(room,19121,out,names)
