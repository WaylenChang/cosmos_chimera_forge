"""Share current sleeve redistribution and batch waist offsets concurrently."""
import perf329
import perf370
import perf379
import perf380
import perf383
import perf384
from perf329 import here,release

room=release.BASE/'perf389'
port=19199


def compile_cloth(room=room,panel=perf384.panel,generate=perf379.generate):
    src=generate()
    start=src.index('void redistribute179(void){')
    end=src.index('}',start)
    body=src[start:end].split('for(side=0;side<2;side++)')[1]
    kernel=(here/'weave369.c').read_text().split('\n',1)[1]
    release.require(kernel.count(' solve182(mode&2);')==1,'Sleeve panel entry')
    kernel=kernel.replace(' solve182(mode&2);',' if(mode==4){'+body+'}else solve182(mode&2);')
    path=room/'solver389.c'
    path.write_text(src+'\n'+kernel)
    return perf370.compile_cloth(room,panel,path)


def transform(source,binary,room=room):
    src=perf383.share(perf384.add_cut(perf380.transform(source,binary,room)))
    a,b=src.index('function worker335('),src.index('const pool338=')
    head,worker,tail=src[:a],src[a:b],src[b:]
    def change(x,y):
        nonlocal worker
        release.require(worker.count(x)==1,x)
        worker=worker.replace(x,y)
    change("balance==='transfer'?api.redistribute179:api.balance","balance==='transfer'?()=>coupled369(4):api.balance")
    change('return api.coupled182(mode);','return mode===4?api.redistribute179():api.coupled182(mode);')
    change('  api.hem369(mode);','  if(mode!==4)api.hem369(mode);')
    change(' let ticket369=0;',""" let ticket369=0,dirty389=true;
 const positions389=face369.subarray(0,3*2337);""")
    change('function upload169(){','function upload169(){dirty389=true;')
    change('  values369.set(face369);','  values369.set(dirty389?face369:positions389);')
    change('lane369.postMessage({ticket,mode});','lane369.postMessage({ticket,mode,refresh:dirty389});')
    change('  data.pose[26]++;','  dirty389=false;data.pose[26]++;')
    head=head.replace('    buf.set(values);\n    k.panel369(1,mode);',
                      '    buf.set(data.refresh?values:values.subarray(0,3*2337));\n    k.panel369(1,mode);')
    release.require('buf.set(data.refresh?' in head,'Missing remote upload guard')
    return head+worker+tail


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
