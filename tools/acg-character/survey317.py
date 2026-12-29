"""Recheck final fallback contacts and repair folded directors."""
import sys
from pathlib import Path
import survey316 as previous
from survey316 import source,change
room=previous.room.parent/'rain82cloth317'
def candidate():
    previous.verify()
    code=previous.candidate()
    helper=Path(__file__).with_name('recover317.js').read_text()
    a=code.index('  intersects(s){',code.index('function thigh301'))
    b=code.index('\n  }\n };',a)
    counter=code[a:b].replace('  intersects(s){',' function count317(s){\n   let total=0;').replace('if(best!==Infinity)return true;', 'if(best!==Infinity)total++;').replace('return false;', 'return total;')
    if 'total++' not in counter:raise ValueError('contact query drift')
    code=change(code,' return {\n  correct303,',helper+counter+'\n }\n return {\n  recover:s=>recover317(s,count317,nearest303),\n  correct303,')
    return change(code,'   const {t,n,p,refs,world,move,lining}=surface;', '   thigh.recover(surface);\n   const {t,n,p,refs,world,move,lining}=surface;')
def verify(stage=False):
    source.prior.verify(stage,room,candidate(),19117)
    for name in ['amemori_sumiha.glb','weave.wasm']:
        if source.digest(room/name)!=source.digest(previous.room/name):raise ValueError(name)
if __name__=='__main__':
    if '--serve' in sys.argv:
        verify()
        source.wasm97.DST=room
        source.wasm97.serve()
    else:verify(True)
