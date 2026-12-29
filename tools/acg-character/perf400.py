"""Keep waist inverses packed from the current skin evaluation to the cut."""
import perf329
import perf372
import perf389
import perf392
from perf329 import release

room=release.BASE/'perf400'
port=19210


def panel(folder):
    return perf372.panel(folder,'surface400.c',',--export=sweep373,--export=resume387,--export=frames357,--export=cut384,--export=write384,--export=pack400')


def transform(source,binary,room=room):
    src=perf392.transform(source,binary,room)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('rows:0,written384:0','rows:0,packed400:0,used400:0,forward400:0,written384:0')
    change('function skirtMaterial(targets,depth,columns,closed,transport=false){',
           'function skirtMaterial(targets,depth,columns,closed,transport=false,mount=new Map()){')
    change('visible=active;solvers=[];finish=skirtFinish(active);',
           'visible=active;solvers=[];finish=skirtFinish(active);const mount=new Map();')
    change('skirtMaterial(group,length,width,closed,true)','skirtMaterial(group,length,width,closed,true,mount)')
    change('skirtMaterial(group,length,width,closed)','skirtMaterial(group,length,width,closed,false,mount)')
    change('  const table=new Map(),map=[];\n  for(let i=0;i<p.count;i++){',"""  // Only the two solvers built together for this mounted target share frames.
  const table=mount.get(t)??new Map(),map=[];
  mount.set(t,table);
  for(let i=0;i<p.count;i++){""")
    change('  pieces.push({t,map,table,skinIndex,skinWeight,p});',"""  if(table.size<=4096){
   table.inv400??=new Float64Array(9*table.size);
   map.table400=table;
  }
  pieces.push({t,map,table,skinIndex,skinWeight,p});""")
    change(' const projectWaist=projector362(nodes,links,columns);',""" for(const q of nodes)q.frame.node400=true;
 const projectWaist=projector362(nodes,links,columns);""")
    change("    if(prior.size!==table.size)throw Error('Waist frame count');", """    if(prior===table){
     if(table.inv400&&table.pose400!==pose)throw Error('Stale waist product');
     window.waistStats351.shared++;
     continue;
    }
    if(table.inv400||prior.inv400||prior.size!==table.size)throw Error('Waist frame ownership');""")
    change('  if(!api.frames357(n,count))throw Error(\'Singular waist support\');',"""  if(!api.frames357(n,count))throw Error('Singular waist support');
  if(table.inv400){
   if(n!==table.size||start)throw Error('Unexpected waist batch');
   api.pack400(n);
   table.inv400.set(new Float64Array(mem,api.cut384(1),9*n));
   table.pose400=pose;
   for(let i=0;i<n;i++)if(rows[i].node400){
    rows[i].m.fromArray(out,25*i);stats.forward400++;
   }
   stats.rows+=n;stats.packed400+=n;
   continue;
  }""")
    change('function write384(map,nodes,columns,closed,t,p,api){','function write384(map,nodes,columns,closed,t,p,api,pose){')
    change('  if(records.size>4096)return false;',"""  if(records.size>4096)return false;
  if(map.table400){
   const rows=Array.from(map.table400.values());
   if(rows.length!==records.size||rows.some((r,i)=>records.get(r)!==i))throw Error('Waist row order');
  }""")
    change(' for(let i=0;i<layout.frames.length;i++)layout.frames[i].inv.toArray(inv,9*i);',""" if(map.table400){
  if(!pose||map.table400.pose400!==pose)throw Error('Stale waist product');
  inv.set(map.table400.inv400);
  window.waistStats351.used400+=layout.frames.length;
 }else for(let i=0;i<layout.frames.length;i++)layout.frames[i].inv.toArray(inv,9*i);""")
    change('write384(map,nodes,columns,closed,t,p,cloth331)','write384(map,nodes,columns,closed,t,p,cloth331,pose)')
    change('   if(closed){\n    const live=t.carrier322;',"""   if(pose&&map.table400){
    let offset=0;
    for(const row of map.table400.values()){
     row.inv.fromArray(map.table400.inv400,offset);offset+=9;
    }
   }
   if(closed){
    const live=t.carrier322;""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf389.compile_cloth(room,panel))
