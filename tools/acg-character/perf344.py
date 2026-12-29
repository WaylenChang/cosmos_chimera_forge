"""Pack each current upper arm once, preserving bin and contact order."""
import perf329
import perf342
from perf329 import release

room=release.BASE/'perf344'
port=19154


def transform(source,binary):
    src=perf342.transform(source,binary,room)
    start=src.index(' const bins172=',src.index('function worker335('))
    end=src.index(' const planes162=',start)
    body=src[start:end]
    def change(a,b):
        nonlocal body
        release.require(body.count(a)==1,a)
        body=body.replace(a,b)
    change(' let binned226=false;', ''' const surface344=new Float64Array(4*ids172.length);
 const offsets344=new Uint32Array(bins172.length+1);
 let binned226=false;''')
    change('   binned226=true;', '''   // Only the skinned body is fixed during the routing trials of one pose.
   let offset=0;
   for(let j=0;j<bins172.length;j++){
    for(const p of bins172[j]){
     p.toArray(surface344,offset);
     surface344[offset+3]=.976*p.lengthSq();
     offset+=4;
    }
    offsets344[j+1]=offset;
   }
   binned226=true;''')
    change('''    for(let j=Math.max(0,b-1);j<=b+1;j++)for(const p of bins172[j]){
     const dot=p.dot(v);
     if(dot>outer&&dot*dot>.976*p.lengthSq())outer=dot;
    }''','''    const end=offsets344[b+2];
    for(let j=offsets344[Math.max(0,b-1)];j<end;j+=4){
     const dot=surface344[j]*v.x+surface344[j+1]*v.y+surface344[j+2]*v.z;
     if(dot>outer&&dot*dot>surface344[j+3])outer=dot;
    }''')
    return src[:start]+body+src[end:]


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room))
