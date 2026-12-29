"""Repeat the full focused history in the unmodified Release 326 player."""
import ctypes
import json
import sys
import traceback
from control352 import draw_probe
from measure328 import run,read
from measure330 import supervise
from measure332 import wait_for_browser
from perf365 import room,release


def probe366(code,probe,out):
    probe=probe.replace("if([0,3,n,30,33,60,63].includes(j)){","{")
    probe=probe.replace("canvas.width=320;canvas.height=320;","canvas.width=renderer.domElement.width;canvas.height=renderer.domElement.height;")
    probe=probe.replace("drawImage(renderer.domElement,0,0,320,320)","drawImage(renderer.domElement,0,0)")
    probe=draw_probe(probe).replace('const draw=[],raw=[];', 'const draw=[],raw=[],repeat=[];let redraw;')
    probe=probe.replace('raw.push([...pixel]);',"""raw.push([...pixel]);
     redraw=()=>{
      const samples=[];
      for(let trial=0;trial<12;trial++){
       renderer.setScissorTest(false);renderer.clear();renderer.setScissorTest(true);
       original.call(this,scene,camera);
       gl.readPixels(266,gl.drawingBufferHeight-203,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
       samples.push([...pixel]);
      }
      return samples;
     };""")
    hook="images.push(canvas.toDataURL('image/png'));"
    release.require(probe.count(hook)==1,'PNG hook')
    probe=probe.replace(hook,hook+"""
     if((name==='run'&&j===4)||(name==='walk'&&j===1))repeat.push({name,j,samples:redraw()});""")
    probe=probe.replace('return {draw,raw,summary:', 'return {repeat,draw,raw,summary:')
    return code[:code.index(' const result=await ev')]+"""
 for(let i=0;i<3;i++){
    const result=await ev("""+json.dumps(probe)+""");
    fs.writeFileSync(process.env.OUT+'/control'+i+'.json',JSON.stringify(result));
    console.log(process.env.OUT,i,result.summary,result.raw[17],result.raw[21]);
 }
 }
"""+code[code.index(' }finally{ws.close()'):]


def worker():
    wait_for_browser('measure365.py')
    release.verify(live=True)
    path=run(False,True,paired=probe366)
    a=read(path,'control0')
    for i in range(3):
        b=read(path,'control'+str(i))
        release.require(all(len(b[key])==24 for key in ('snapshots','draw','raw','images')),'Incomplete control history')
        release.require(len(b['repeat'])==2,'Missing repeated renders')
        print('Round',i,'same state',a['snapshots']==b['snapshots'],'same draw',a['draw']==b['draw'],
              'changed images',[j for j in range(24) if a['images'][j]!=b['images'][j]])
        for j,item in zip((17,21),b['repeat'],strict=True):
            release.require(len(item['samples'])==12 and item['j']==b['snapshots'][j]['j'] and
                            'chr_'+item['name']==b['snapshots'][j]['clip'],'Wrong control frame')
            print(item['name'],item['j'],'raw',b['raw'][j],'repeats',sorted(set(map(tuple,item['samples']))))


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,3600)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Control 366 interrupted',0x30)
            raise
