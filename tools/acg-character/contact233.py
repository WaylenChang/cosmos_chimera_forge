"""Measure live strap/sleeve contact positions in the chest frame, with the full startup history."""
from rails232 import room,here,TemporaryDirectory,Path,subprocess,os,json
from probe214 import change


def sample(folder):
    code=(folder/'mineHold.js').read_text().split(' const results=[],pictures={};')[0]
    source=(here/'contact_cloth86.js').read_text()
    code+=' const clips=[...asset.actualClips],ray=new THREE.Ray(),hit=new V();\n'
    src=source[source.index(' function tree('):source.index(' function scan(')]
    src=change(src,'if(x.box.intersectsBox(y.box)&&(cut(x.tri,y.tri)||cut(y.tri,x.tri)))n++;','''if(x.box.intersectsBox(y.box)&&(cut(x.tri,y.tri)||cut(y.tri,x.tri))){
    n++;
    const point=q=>q.clone().applyMatrix4(inverse).toArray();
    contacts.push({band:label,row:[...strap.geometry.index.array.slice(y.i,y.i+3)].map(i=>Math.floor(i/width)%rows),
      cloth:other,rc:[...silk.geometry.index.array.slice(x.i,x.i+3)].map(i=>[Math.floor((i%2337)/57),i%57]),
      bandPoints:y.tri.map(point),clothPoints:x.tri.map(point),point:point(hit)});
   }''')
    code+=src
    driver=(here/'rails232.js').read_text()
    code+=driver[:driver.index(' function intersections()')]
    code+=''' const n=Math.ceil(c.duration*30-1e-7);
 for(let j=0;j<=12;j++){
  window.freeze=j>0;pose(Math.min(j/30,c.duration));window.freeze=true;
 }
 const b=body.skeleton,i=b.bones.findIndex(j=>j.name==='UpperChest');
 const inverse=new M().multiplyMatrices(b.bones[i].matrixWorld,b.boneInverses[i]).invert();
 const contacts=[];
 let label,other,width,rows,strap,silk;
 for(const m of bands()){
  label=m.name;
  if(!/^(Shoulder_strap|Strap_pad|Strap_leather)/.test(label))continue;
  strap=m;width=label.startsWith('Shoulder_strap')?7:9;rows=strap.geometry.attributes.position.count/(width*2);
  const bound=slice(strap);
  for(const {mesh:q} of v.meshes)if(q.visible&&q.name.startsWith('Draped_silk')){
   silk=q;other=q.name;count(slice(silk),bound,false);
  }
 }
 return {summary:contacts.length,contacts};
})()'''
    runner=(folder/'verify.cjs').read_text().replace('const room=__dirname;', 'const room=path.dirname(__dirname);').replace('process.chdir(room);','process.chdir(__dirname);')
    with TemporaryDirectory(dir=folder) as path:
        tmp=Path(path)
        (tmp/'measure.cjs').write_text(runner)
        (tmp/'mineHold.js').write_text(code)
        subprocess.run(['node',tmp/'measure.cjs','detail'],env={**os.environ,'OUT':'measure'},check=True,timeout=410)
        data=json.loads((tmp/'measure/result.json').read_bytes())
        assert data['summary']==36
        (folder/'rails232/contact.json').write_text(json.dumps(data))


if __name__=='__main__':
    sample(room)
