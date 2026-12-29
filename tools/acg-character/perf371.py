"""Advance independent ornament draws while the current sleeve jobs finish."""
import perf329
import perf370
from perf329 import release

room=release.BASE/'perf371'
port=19181


def transform(source,binary,room=room):
    return add_early(perf370.transform(source,binary,room))


def add_early(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change(' let outfit,pack86,drawn=false;',""" let outfit,pack86,drawn=false,late371=null;
 const stats371=window.ornament371??={starts:0,ends:0,early:0,late:0,total:0};
 function apply371(record){
  const {piece,start}=record,{p,g}=piece,data=window.batch98.data;
  let i=5*start;
  for(let v=0;v<p.count;v++,i+=5)p.setXYZ(v,data[i],data[i+1],data[i+2]);
  finish230(piece,record);p.needsUpdate=true;normals94(g);
 }""")
    change(' return {groups,pieces,hairNodes:hair,restore,',""" return {groups,pieces,hairNodes:hair,restore,
  begin371(){
   if(late371)throw Error('Unfinished ornament draw');
   if(!window.batch98)return;
   const early=piece=>piece.g!==piece.source&&piece.m.userData.wardrobeSlot!=='bottoms';
   late371=window.batch98.accessories(pieces,matrices,groups94,early);
   if(!late371)return;
   const layout=window.batch98.layout;
   stats371.starts++;stats371.total+=layout.n;
   for(const r of layout.parts)if(r.visible&&early(r.piece)){
    apply371(r);stats371.early+=r.piece.p.count;
   }
  },""")
    change('   if(window.batch98?.accessories(pieces,matrices,groups94)){',"""   if(late371){
    for(const r of late371())if(r.visible){
     apply371(r);stats371.late+=r.piece.p.count;
    }
    late371=null;stats371.ends++;
    view.cloth86?.finishHardware?.();
    drawn=true;return;
   }
   if(window.batch98?.accessories(pieces,matrices,groups94)){""")
    change('  accessories(pieces,matrices,groups94){','  accessories(pieces,matrices,groups94,early=null){')
    change('   const pivot=new THREE.Vector3();\n   for(const r of layout.parts){',"""   const pivot=new THREE.Vector3();
   // fit and tension can overwrite the first 256 KiB. Keep all matrices
   // beyond that scratch and repack late positions from the finished skirt.
   if(early&&5*layout.n<32768)return false;
   const late=[];
   function upload371(r){""")
    change('    if(!r.visible)continue;\n    const j=r.part;', '    if(!r.visible)return;\n    const j=r.part;')
    change('   run(0,layout.n);\n   stats.matrixBatches++;',"""   for(const r of layout.parts){
    if(early&&!early(r.piece)){late.push(r);continue}
    upload371(r);
    if(early&&r.visible)k.dispatch(ptr,0,r.start,r.start+r.piece.p.count);
   }
   if(early)return ()=>{
    if(layout!==this.layout)throw Error('Changed accessory mount within a step');
    for(const r of late){
     upload371(r);
     if(r.visible)k.dispatch(ptr,0,r.start,r.start+r.piece.p.count);
    }
    stats.matrixBatches++;
    return late;
   };
   run(0,layout.n);
   stats.matrixBatches++;""")
    change('   if(join){join();window.phase105("sleeveJoin")}',"""   if(overlap349&&view.defer96&&view.fabric26?.swing85){
    view.fabric26.swing85.begin371();window.phase105("earlyOrnaments");
   }
   if(join){join();window.phase105("sleeveJoin")}""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room))
