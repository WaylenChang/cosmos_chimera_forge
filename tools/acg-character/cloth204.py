"""Restore compressed hem edges only when the entire free seam is short."""
from cloth203 import room as base, ROOT, digest, wasm97, publish
from cloth199 import embed_kernel
import sys

room = ROOT/'rain82cloth204'


def stage():
    if digest(base/'studio.js')!='7a32ed82fa24eb7b4931afd7ff1e4a04b3a446c1600fecc6e27e72102a99681b':
        raise ValueError('203 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    kernel=(base/'weave.c').read_text()
    start=kernel.index('static void hem189(void)')
    hem=kernel[start:]
    for old,new in [
        ('double peak=0;', 'double peak=0,slack=0,width=0;'),
        ('if(e>peak)peak=e;', 'if(e>peak)peak=e;slack-=e;width+=seam189(c);'),
        ('if(peak<.006)return;', '''// The joined edge resists compression weakly so it can still fold.
 // Ramp its response over the first four percent of net shortening.
 double rebound=.1*clamp(slack/(.04*width+1e-12),0,1);
 if(peak<.006&&rebound==0)return;'''),
        ('if(extra<=0)continue;', 'if(l<1e-10)continue;\n   if(extra<0)extra*=rebound;'),
    ]:
        if hem.count(old)!=1:
            raise ValueError(old)
        hem=hem.replace(old,new)
    room.mkdir(exist_ok=True)
    publish(base,room,embed_kernel(base,room,code,kernel[:start]+hem),19004,19005)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
