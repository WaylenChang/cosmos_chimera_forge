"""Repeat the untouched 326 run at a known silhouette pixel, including draw inputs."""
import base64
import ctypes
import io
import json
import sys
import traceback
from PIL import Image
from measure328 import run,read
from measure330 import supervise
from measure332 import wait_for_browser
from perf351 import room,release


def draw_probe(probe,trace=False):
    probe=probe.replace('const snapshots=[],', 'const draw=[],raw=[];const snapshots=[],').replace('const batches=[],snapshots=', 'const draw=[],raw=[];const batches=[],snapshots=')
    probe=probe.replace('fixed.render();','''
    const original=renderer.render;
    renderer.render=function(scene,camera){
     const direct=this.renderBufferDirect,calls=[];
     this.renderBufferDirect=function(eye,stage,geo,mat,obj,group){
      calls.push([obj,mat.name,mat.side,mat.opacity,group?.start,group?.count,
                  geo.drawRange.start,geo.drawRange.count]);
      return direct.apply(this,arguments);
     };
     try{original.call(this,scene,camera)}finally{this.renderBufferDirect=direct}
     if(!calls.length)throw Error('Missing native render submissions');
     const checksum=array=>{
      if(!array)return null;
      let h=2166136261;
      const bytes=new Uint8Array(array.buffer,array.byteOffset,array.byteLength);
      for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619);
      return h;
     };
     const meshes=[],indices=new Map();
     scene.traverseVisible(m=>{
      if(!m.isMesh)return;
      const g=m.geometry;indices.set(m,meshes.length);
      meshes.push([m.name,checksum(g.index?.array),checksum(g.attributes.position.array),
        checksum(g.attributes.normal?.array),checksum(g.attributes.uv?.array),
        checksum(m.skeleton?.boneMatrices),m.matrixWorld.toArray(),
        m.morphTargetInfluences?.slice(),m.material.name,m.material.opacity,m.material.side]);
     });
     const gl=renderer.getContext(),pixel=new Uint8Array(4);
     gl.readPixels(266,gl.drawingBufferHeight-203,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
     raw.push([...pixel]);
     const order=calls.map(([o,...rest])=>[indices.get(o)??o.name,...rest]);
     draw.push({meshes,order,eye:camera.matrixWorld.toArray(),projection:camera.projectionMatrix.toArray(),
       viewport:Array.from(gl.getParameter(gl.VIEWPORT)),samples:gl.getParameter(gl.SAMPLES)});
    };
    try{fixed.render()}finally{renderer.render=original}
''').replace('return {summary:', 'return {draw,raw,summary:').replace('return {batches,jobs,strip:', 'return {batches,jobs,draw,raw,strip:')
    if trace:
        probe=probe.replace('const direct=this.renderBufferDirect,calls=[];',"""
     const direct=this.renderBufferDirect,calls=[],coverage=[];
     const watch=draw.length===17||draw.length===21;
     const ctx=this.getContext(),rgba=new Uint8Array(4);
     function inspect(){
      ctx.readPixels(266,ctx.drawingBufferHeight-203,1,1,ctx.RGBA,ctx.UNSIGNED_BYTE,rgba);
      return rgba.join(',');
     }
     let last=watch?inspect():null;""")
        probe=probe.replace('return direct.apply(this,arguments);',"""
      const result=direct.apply(this,arguments);
      if(watch){
       const value=inspect();
       if(value!==last){
        coverage.push({at:calls.length-1,mesh:obj.name,material:mat.name,from:last,to:value,
          depth:[mat.depthTest,mat.depthWrite,mat.depthFunc],blend:mat.blending,
          alphaTest:mat.alphaTest,transparent:mat.transparent,side:mat.side,
          modelView:obj.modelViewMatrix.toArray(),bind:obj.bindMatrix?.toArray(),
          inverse:obj.bindMatrixInverse?.toArray()});
        last=value;
       }
      }
      return result;""").replace('draw.push({meshes,order,eye:', 'draw.push({meshes,order,coverage,eye:')
    return probe


def control(code,probe,out):
    probe=probe.replace("['climb_move',12],['run',6],['walk',3]","['run',4]")
    probe=probe.replace("if([0,3,n,30,33,60,63].includes(j)){","{")
    probe=probe.replace("canvas.width=320;canvas.height=320;","canvas.width=renderer.domElement.width;canvas.height=renderer.domElement.height;")
    probe=probe.replace("drawImage(renderer.domElement,0,0,320,320)","drawImage(renderer.domElement,0,0)")
    probe=draw_probe(probe)
    return code[:code.index(' const result=await ev')]+"""
 for(let i=0;i<5;i++){
    const result=await ev("""+json.dumps(probe)+""");
    fs.writeFileSync(process.env.OUT+'/control'+i+'.json',JSON.stringify(result));
    console.log(process.env.OUT,i,result.summary,result.raw.at(-1));
 }
 }
"""+code[code.index(' }finally{ws.close()'):]


def worker():
    wait_for_browser('measure351.py')
    release.verify(live=True)
    path=run(False,True,paired=control)
    a=read(path,'control0')
    release.require(len(a['draw'])==len(a['snapshots'])==len(a['images'])==5,'Missing draw')
    for i in range(5):
        b=read(path,'control'+str(i))
        print('Round',i,'same state',a['snapshots']==b['snapshots'],'same draw',a['draw']==b['draw'])
        for j,(x,y) in enumerate(zip(a['images'],b['images'],strict=True)):
            left,right=[Image.open(io.BytesIO(base64.b64decode(z.split(',')[1]))).convert('RGBA') for z in (x,y)]
            release.require(left.size==right.size==(560,650),'Native size changed')
            if j==4 or left.tobytes()!=right.tobytes():
                print(j,'raw',b['raw'][j],'PNG',right.getpixel((266,202)),'changed pixels',
                      sum(p!=q for p,q in zip(left.get_flattened_data(),right.get_flattened_data(),strict=True)))


if __name__=='__main__':
    if '--worker' in sys.argv:
        worker()
    else:
        try:
            supervise(room,__file__,2100)
        except Exception as error:
            traceback.print_exc()
            ctypes.windll.user32.MessageBoxW(None,str(error),'Control 352 interrupted',0x30)
            raise
