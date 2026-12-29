"""Offline, same-input sleeve diagnostic. Never use these timings as viewer FPS."""
from replay161 import build_replay
from perf333 import room, release
import subprocess
import sys


def solver(folder):
    js=build_replay(folder,'surface166.cjs')
    body=js[js.index('function armContact196('):js.index('const totals=[];')]
    body=body.replace('return {rest,draw154};','return {draw154,dirs172};')
    if folder!=release.DEST:
        src=(folder/'studio.js').read_text(encoding='utf8')
        body=src[src.index('const module330='):src.index('function waistPanels(')]+body
    return '(()=>{'+body+';return update})()'


if __name__=='__main__':
    driver="""
const THREE=require('./vendor/three.min.js'),V=THREE.Vector3;globalThis.window={};
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
const fs=require('fs'),assert=require('node:assert/strict');
const {results,tri,meshIds}=JSON.parse(fs.readFileSync(process.argv[2]));
const baseline=BASE;
const trial=TRIAL;
const totals=[0,0],diffs=[];
for(const [i,sample] of results.slice(0,Number(process.argv[3])).entries()){
 for(const state of sample.material){
  const out=[];
  for(const idx of i%2?[1,0]:[0,1]){
   const start=performance.now();
   out[idx]=[baseline,trial][idx]({...state,sample});
   totals[idx]+=performance.now()-start;
  }
  for(const field of ['draw154','dirs172']){
   assert(out[0][field].length===2&&out[1][field].length===2);
   for(let f=0;f<2;f++){
    const a=out[0][field][f],b=out[1][field][f];
    assert(a.length===2337&&b.length===2337);
    for(let k=0;k<a.length;k++){
     if(!a[k].equals(b[k])||!Number.isFinite(a[k].lengthSq()))throw Error([i,state.side,field,f,k,a[k].toArray(),b[k].toArray()].join(' '));
    }
   }
  }
 }
 console.log(i,sample.motion,sample.material.length,totals);
}
console.log(window.foldStats330,window.shellStats333);
assert(window.foldStats330.jobs>0&&window.shellStats333.jobs>0);
assert(!window.foldStats330.fallback&&!window.shellStats333.fallback);
"""
    if '--336' in sys.argv:
        from perf336 import room
        driver+='\nconsole.log(window.prefixStats336);assert(window.prefixStats336.shared>0);'
    if '--334' in sys.argv:
        from perf334 import room
        driver+='\nconsole.log(window.turnStats334);assert(window.turnStats334.jobs>0);'
    driver=driver.replace('BASE',solver(release.DEST)).replace('TRIAL',solver(room))
    subprocess.run(['node','-',release.BASE/'rain82cloth293/bowShots/result.json',sys.argv[1] if len(sys.argv)>1 else '13'],
                   input=driver.encode(),check=True,creationflags=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0))
