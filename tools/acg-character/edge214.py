"""Record extremal rows around the measured compression without duplicating geometry dumps."""
from cloth214 import room
from pathlib import Path
import os,subprocess,json,base64

def capture(folder=room,tag='edge214',running=False):
    source=(folder/'surface.js').read_text()
    start=source.index(' for(const [id,c] of clips.filter')
    end=source.index('  v.mixer.stopAllAction();',start)
    source=source[:start]+""" for(const [id,c] of clips.filter(([,c])=>c.name==='chr_atk_bow_cone')){
"""+source[end:]
    source=source[:source.index('   window.material165=')]+"""   if(rows.length>20)break;
   window.material165=null;window.trace163={};
"""+source[source.index('   action.enabled=true;action.paused=false;v.mixer.setTime'): ]
    source=source[:source.index('   if(window.material165)results.push')]+"""   if(rows.length>=15){
    const {panels,pictures,source}=captureGeometry();
    const metrics=panels.map((panel,k)=>{
     const p=panel.points.slice(0,2337).map(x=>new V(...x));
     const rest=p.map((_,i)=>new V().fromArray(source[k],3*i));
     function widths(a){
      return Array.from({length:41},(_,r)=>{
       let width=0;for(let j=r*57+1;j<(r+1)*57;j++)width+=1000*a[j].distanceTo(a[j-1]);
       return width;
      });
     }
     const cut=widths(rest),posed=widths(p);
     return {cut,posed,delta:posed.map((x,i)=>x-cut[i])};
    });
    const traces={};
    for(const [side,stages] of Object.entries(window.trace163)){
     traces[side]={};
     for(const [stage,panels] of Object.entries(stages)){
      traces[side][stage]=panels.map(([,edge])=>edge.slice(1).reduce((sum,v,i)=>sum+1000*new V(...edge[i]).distanceTo(new V(...v)),0));
     }
    }
    results.push({step:rows.length,metrics,pictures,traces});
   }
   rows.push(t);
  }
 }
 return {summary:results.length,results};
})([0,0,true])
"""
    if running:
        source=source.replace("c.name==='chr_atk_bow_cone'","c.name==='chr_run'").replace('rows.length>=15','rows.length>=18').replace('rows.length>20','rows.length>23')
    (folder/'edge214.js').write_text(source)
    (folder/'edge214.cjs').write_text((folder/'surface.cjs').read_text().replace("'surface.js'","'edge214.js'"))
    subprocess.run(['node',folder/'edge214.cjs','detail'],check=True,env={**os.environ,'OUT':tag,'FAST':'1'})
    result=folder/tag/'result.json'
    data=json.loads(result.read_bytes())
    assert data['summary']==6
    for row in data['results']:
        for j,url in enumerate(row['pictures']):
            (folder/tag/f"{row['step']}_{j}.jpg").write_bytes(base64.b64decode(url.split(',')[1]))
        for k,q in enumerate(row['metrics'][:2]):
            i=max(range(41),key=lambda i:abs(q['delta'][i]))
            print(row['step'],k,i,round(q['cut'][i],2),round(q['posed'][i],2),round(q['delta'][i],2))


if __name__=='__main__':
    capture()
