"""Independent 315 derivative. Keep the mounted hardware passes intact."""
from pathlib import Path
import sys
import survey315 as source
from probe214 import change
room=source.room.parent/'rain82cloth316'
def candidate():
    source.verify()
    s=source.candidate()
    code=Path(__file__).with_name('relax316.js').read_text()
    s=change(s,' function correct303(active){',code+' function correct303(active,blocked){')
    s=change(s,'  }\n }\n return {\n  correct303,','   relax316(s,spin,blocked);\n  }\n }\n return {\n  correct303,')
    return change(s,'thigh.correct303(active);','thigh.correct303(active,thigh.intersects);')
def verify(stage=False):
    source.prior.verify(stage,room,candidate(),19116)
    for name in ['amemori_sumiha.glb','weave.wasm']:
        if source.digest(room/name)!=source.digest(source.room/name):raise ValueError(name)
if __name__=='__main__':
    if '--serve' in sys.argv:
        verify()
        source.wasm97.DST=room
        source.wasm97.serve()
    else:verify(True)
