"""Share current waist matrices and project the waist links in strict order."""
import perf329
import perf339
import perf342
import perf350
from perf329 import release,here

room=release.BASE/'perf351'
port=19161


def panel(folder):
    return perf339.compile_cloth(folder,'waist351.c',
        ',--export=rays347,--export=unfold347,--export=waist351,--export=project351')


def transform(source,binary,room=room):
    return add_waist(perf350.transform(source,binary,room))


def add_waist(src):
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('function solveFabric({fixed,free,links,steps,',
           (here/'waist351.js').read_text()+'function solveFabric({fixed,free,links,projection,steps,')
    change('   if(pass%2)for(let i=links.length-1;i>=0;i--)project(links[i]);',
           '''   if(projection)projection(pass);
   else if(pass%2)for(let i=links.length-1;i>=0;i--)project(links[i]);''')
    change(' return (dt,legs,support,moving)=>{',''' const projectWaist=waist351(nodes,links,columns);
 return (dt,legs,support,moving,pose)=>{''')
    change('  const support=[],moving=[];\n  for(const solve of solvers)solve(dt,legs,support,moving);',
           '''  const support=[],moving=[],pose=window.baseline329?null:new Map();
  for(const solve of solvers)solve(dt,legs,support,moving,pose);''')
    change('  solveFabric({steps,h,reset,fixed,free,links,drag:5,',
           '  solveFabric({steps,h,reset,fixed,free,links,projection:pose?projectWaist:null,drag:5,')
    change('   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);\n   for(const {offset,m:frame,inv} of table.values()){',
           '''   // A transport cut and its visible partner use the same geometry
   // and skin weights. Only reuse transforms during this waist evaluation.
   const prior=pose?.get(m);
   if(prior){
    if(prior.size!==table.size)throw Error('Waist frame count');
    for(const [key,entry] of table){
     const original=prior.get(key);
     entry.m.copy(original.m);entry.inv.copy(original.inv);
    }
    window.waistStats351.shared++;
    continue;
   }
   if(pose){pose.set(m,table);window.waistStats351.prepared++}
   outer.multiplyMatrices(m.matrixWorld,m.bindMatrixInverse);
   for(const {offset,m:frame,inv} of table.values()){''')
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf342.compile_cloth(room,panel=panel))
