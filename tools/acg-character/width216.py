"""Find where transverse errors appear on the supported sleeve, with full chronology."""
from cloth215 import room
import os,subprocess,json,base64
from pathlib import Path


def inspect(folder=room):
    code=(folder/'surface.js').read_text()
    a=code.index(' for(const [id,c] of clips.filter')
    b=code.index('  v.mixer.stopAllAction();',a)
    code=code[:a]+""" const selected={chr_run:[0,1,2,3,9,20,21,22]};
 for(const [id,c] of clips.filter(([,c])=>c.name in selected)){
"""+code[b:]
    code=code[:code.index('   window.material165=')]+"""   window.material165=null;
   window.trace163=selected[c.name].includes(rows.length)?{}:null;
"""+code[code.index('   action.enabled=true;action.paused=false;v.mixer.setTime'):]
    code=code[:code.index('   if(window.material165)results.push')]+"""   if(window.trace163){
    const {panels,pictures,source}=captureGeometry();
    const metrics=panels.map((panel,k)=>{
     const p=panel.points.slice(0,2337).map(x=>new V(...x));
     const rest=p.map((_,i)=>new V().fromArray(source[k],3*i));
     const measure=a=>Array.from({length:41},(_,r)=>{
      let width=0;for(let j=r*57+1;j<(r+1)*57;j++)width+=1000*a[j].distanceTo(a[j-1]);
      return width;
     });
     const cut=measure(rest),posed=measure(p);
     const delta=posed.map((x,i)=>x-cut[i]);
     const row=delta.reduce((r,v,i)=>Math.abs(v)>Math.abs(delta[r])?i:r,0);
     const pitch=a=>Array.from({length:56},(_,j)=>1000*a[57*row+j].distanceTo(a[57*row+j+1]));
     return {cut,posed,delta,row,spacing:pitch(p),original:pitch(rest)};
    });
    results.push({step:rows.length,metrics,pictures});
   }
   rows.push(t);
  }
 }
 return {summary:results.length,results};
})([0,0,true])
"""
    (folder/'width216.js').write_text(code)
    (folder/'width216.cjs').write_text((folder/'surface.cjs').read_text().replace("'surface.js'","'width216.js'"))
    tag='width216'
    subprocess.run(['node',folder/'width216.cjs','detail'],check=True,env={**os.environ,'OUT':tag,'FAST':'1'})
    result=folder/tag/'result.json'
    data=json.loads(result.read_bytes())
    if data['summary']!=8:raise ValueError('Incomplete samples')
    for row in data['results']:
        for j,url in enumerate(row['pictures']):
            (folder/tag/f"{row['step']}_{j}.jpg").write_bytes(base64.b64decode(url.split(',')[1]))
        for k,q in enumerate(row['metrics']):
            i=q['row']
            if abs(q['delta'][i])>25:
                print(row['step'],k,i,round(q['cut'][i],2),round(q['delta'][i],2),round(max(q['spacing']),2))


if __name__=='__main__':
    inspect()
