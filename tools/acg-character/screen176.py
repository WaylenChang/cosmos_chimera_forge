"""Offline screen of the measured shell on identical material and skin input."""
from cloth176 import room,base,here
from replay161 import replay
from pathlib import Path
import json
import sys


def screen(d,control=base,output=None):
    out = output or d/'screen176'
    out.mkdir(exist_ok=True)
    src=(d/'studio.js').read_text(encoding='utf8')
    marker='support172();trace163("final");'
    assert src.count(marker)==1
    (out/'studio.js').write_text(src.replace(marker,'support172();frame.sample.field=dirs172;trace163("final");'),encoding='utf8')
    driver=(here/'surface166.cjs').read_text()
    driver=driver.replace('// INSERT',(here/'measure173.js').read_text()+'\n// INSERT')
    driver=driver.replace('  hits.push(test',"""
  let lengthError=0,widthError=0,maxEdge=0;
  const rest=state.rest[f];
  for(let j=0;j<2337;j++){
   const p=points[j],q=points[j+2337],gap=p.distanceTo(q);
   q.copy(p).addScaledVector(sample.field[f][j],gap);
  }
  const a=new V(),b=new V();
  for(const stride of [1,57]){
   const size=stride===1?57:41;
   for(let line=0;line<2337/size;line++){
    let length=0;
    const start=stride===1?line*57:line;
    for(let j=start+stride;j<start+stride*size;j+=stride){
     const l=points[j].distanceTo(points[j-stride]);
     length+=l-a.fromArray(rest,j*3).distanceTo(b.fromArray(rest,(j-stride)*3));
     if(stride===1)maxEdge=Math.max(maxEdge,1000*l);
    }
    if(stride===1)widthError=Math.max(widthError,1000*Math.abs(length));
    else lengthError=Math.max(lengthError,1000*Math.abs(length));
   }
  }
  q.source={attributes:{position:new THREE.BufferAttribute(Float64Array.from(sample.source[i]),3)}};
  measureWalls(q,points);
  let mass=0,localError=0;
  for(const geo of [q.geo,q.binding]){
   const ix=geo.index.array;
   const cross=new V(),x=new V(),y=new V(),z=new V();
   for(let k=0;k<ix.length;k+=3){
    const i=ix[k],j=ix[k+1],t=ix[k+2];
    if(Math.max(i,j,t)>=2337)continue;
    x.fromArray(rest,i*3);
    const initial=cross.crossVectors(y.fromArray(rest,j*3).sub(x),z.fromArray(rest,t*3).sub(x)).length();
    const now=cross.crossVectors(y.subVectors(points[j],points[i]),z.subVectors(points[t],points[i])).length();
    mass+=initial;localError+=Math.abs(now-initial);
   }
  }
  wallStats.get(q).local=100*localError/mass;
  sample.stats??=[];
  sample.stats.push({...wallStats.get(q),lengthError,widthError,maxEdge});
  hits.push(test""").replace('totals.push([sample.motion,original,hits]);','totals.push([sample.motion,sample.stats,hits]);')
    driver=driver.replace(" console.log(sample.motion,original.join('/'),hits.join('/'));"," if(hits.some(Boolean))console.log(sample.motion,hits);")
    driver+="\nfs.writeFileSync("+json.dumps(str(out/'stats.json'))+",JSON.stringify(totals));"
    (out/'screen.cjs').write_text(driver)
    replay(out,False,control/'surface/result.json',out/'screen.cjs')
    data=json.loads((out/'stats.json').read_text())
    rows=[r for _,stats,_ in data for r in stats]
    assert len(rows)==40
    print(d.name,round(sum(r['local'] for r in rows)/len(rows),3),{k:round((sum if k in ['opposed','thin','reversed'] else max)(abs(r[k]) for r in rows),4) for k in rows[0]},flush=True)


if __name__=='__main__':
    screen(room)
