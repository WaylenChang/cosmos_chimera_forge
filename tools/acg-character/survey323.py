"""Rest cut studies. Keep the animated asset and 322 solver fixed."""
import sys,json,subprocess
from pathlib import Path
import survey322 as base
import resume_cut322 as audit
import focus318 as capture

root=base.room.parent
ports=dict(A=19124,B=19125,C=19126)
def build(k,stage=False):
    port=ports[k]
    room=root/('rain82cloth'+k+'323')
    code=base.candidate()
    if audit.digest(code.encode())!=audit.SELECTED:raise ValueError('322 drift')
    if stage:base.source.prior.verify(True,room,code,port)
    for f in ['amemori_sumiha.glb','weave.wasm']:
        if base.source.digest(room/f)!=base.source.digest(base.room/f):raise ValueError(f)
    patch=Path('cut323.js').read_text().replace('VARIANT',k)
    code=base.change(code,'  p.setXYZ(i,x-dx,1.071-down,z-dz);','  p.setXYZ(i,x-dx,1.071-down,z-dz);\n'+patch)
    if stage:(room/'studio.js').write_bytes(code.encode())
    base.source.prior.verify(False,room,code,port)
    return room

def probe():
    p=capture.instrument()
    p=base.change(p,'window.trace318=steps.includes(step)?{}:null;','window.slipTrace322=[];window.trace318=steps.includes(step)?{}:null;')
    return base.change(p,'extra,trace:window.trace318','extra,slip:window.slipTrace322,cut:window.cut323,trace:window.trace318')

if __name__=='__main__':
    mode,k,*args=sys.argv[1:]
    room=build(k,mode=='stage')
    if mode=='serve':
        base.source.wasm97.DST=room
        base.source.wasm97.serve()
    elif mode=='run':
        capture.probe.source.probe=probe
        capture.probe.run(room,ports[k],k+args[0],args[1:])
