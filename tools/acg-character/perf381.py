"""Keep static influence streams separate from pose scratch and dynamic cuts."""
import perf329
import perf379
import perf380
from perf329 import release,here

room=release.BASE/'perf381'
port=19191


def transform(source,binary):
    src=perf380.transform(source,binary,room)
    return add_streams(src)


def add_streams(src):
    start=src.index('window.chest102=(()=>')
    head,body=src[:start],src[start:]
    def change(a,b):
        nonlocal body
        release.require(body.count(a)==1,a)
        body=body.replace(a,b)
    change(' const stats={fields:0,parallel:0,rayWait:0,mapWait:0',' const stats={fields:0,parallel:0,rayWait:0,mapWait:0,reusedBody:0,reusedChest:0,reusedPose:0,saved381:0')
    upload="""
 let body381=null,previous381=[],pose381=null;
 function upload381(slot,weight,ids,w,s){
  const old=!window.baseline329&&slot&&slot.weight===weight&&slot.ids===ids&&
    slot.w===w&&slot.s===s&&slot.wv===w.version&&slot.sv===s.version&&
    slot.wa===w.array&&slot.sa===s.array&&slot.end===ids+4*s.array.length;
  if(old){
   stats.saved381+=slot.end-weight;
   return slot;
  }
  new Float32Array(bytes,weight,w.array.length).set(w.array);
  new Uint32Array(bytes,ids,s.array.length).set(s.array);
  return {weight,ids,w,s,wv:w.version,sv:s.version,wa:w.array,sa:s.array,end:ids+4*s.array.length};
 }"""
    if "chestRemote:0" in body:
        change(" return {stats,",upload+"\n return {stats,")
    else:
        change("saved381:0};","saved381:0};"+upload)
    change('   const indices=weights+w.array.byteLength,samples=indices+s.array.length*4;',
           """   // Keep the large body's influences beyond all ordinary field uploads.
   // Oversized fallback uploads invalidate that whole region before writing.
   const resident=!window.baseline329&&!lining&&p.count>32768&&weights<=72*mb&&
    72*mb+w.array.byteLength+4*s.array.length<=94*mb&&weights+4*ids.length<=72*mb;
   const at381=resident?72*mb:weights,indices=at381+w.array.byteLength;
   const samples=resident?weights:indices+s.array.length*4;
   if(!resident&&samples+4*(ids?.length||0)>72*mb)body381=null;""")
    change('   new Float32Array(bytes,weights,w.array.length).set(w.array);\n   new Uint32Array(bytes,indices,s.array.length).set(s.array);',
           """   const stream=upload381(resident?body381:null,at381,indices,w,s);
   if(resident){
    if(stream===body381)stats.reusedBody++;
    body381=stream;
   }""")
    change('k.field104(64*mb,mat,pos,weights,indices,samples,','k.field104(64*mb,mat,pos,at381,indices,samples,')
    change('   let total=0,offset=28*mb,entry=0;',"""   let total=0,offset=28*mb,entry=0;
   // Only the immediately preceding complete layout is eligible. A failed
   // partial upload must never leave a valid description of overwritten data.
   const prior=previous381,next=[];
   previous381=[];""")
    change("""    new Float32Array(bytes,weight,w.array.length).set(w.array);
    new Uint32Array(bytes,ids,s.array.length).set(s.array);
    new Uint32Array(bytes,idx,index.length).set(index);""","""    const old=prior[next.length];
    const stream=upload381(old,weight,ids,w,s);
    if(stream===old)stats.reusedChest++;
    if(!window.baseline329&&old&&old.index===index&&old.end===idx)stats.saved381+=index.byteLength;
    else new Uint32Array(bytes,idx,index.length).set(index);
    stream.index=index;next.push(stream);""")
    change('   flag[2]=entry/8;', '   previous381=next;\n   flag[2]=entry/8;')
    change('field(dst,m,transform,bones,ids,arm,side,lining){',
           'field(dst,m,transform,bones,ids,arm,side,lining,pose){')
    change('   for(let i=0;i<bones.length;i++)bones[i].toArray(a,48+i*16);',"""   if(!window.baseline329&&pose&&pose381===pose){
    stats.reusedPose++;stats.saved381+=128*bones.length;
   }else{
    for(let i=0;i<bones.length;i++)bones[i].toArray(a,48+i*16);
    pose381=pose;
   }""")
    for a,b in [
        (' const projected=bones.map(()=>new M());',' let fieldPose381;\n const projected=bones.map(()=>new M());'),
        ('  bones.forEach((b,i)=>b.multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]));',
         '  fieldPose381={};\n  bones.forEach((b,i)=>b.multiplyMatrices(skin.bones[i].matrixWorld,skin.boneInverses[i]));'),
        ('field(field,body,map,bones,ids,arm,side,false)','field(field,body,map,bones,ids,arm,side,false,fieldPose381)'),
        ('field(lining,mesh,transform,bones,null,false,side,true)','field(lining,mesh,transform,bones,null,false,side,true,fieldPose381)')]:
        release.require(head.count(a)==1,a)
        head=head.replace(a,b)
    return head+body


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf379.compile_cloth(room))
