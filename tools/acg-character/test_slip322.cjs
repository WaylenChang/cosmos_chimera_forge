const assert=require('node:assert/strict'),fs=require('node:fs');
const THREE=require('../../vendor/three.min.js'),V=THREE.Vector3;
const src=fs.readFileSync(__dirname+'/slip322.js','utf8');
assert(!src.includes('chr_'));
const setup=Function('THREE','window',src+';return slip322')(THREE,{});
const h=1/120;
function grid(red){
 const nodes=[],index=(r,c)=>4*r+(c+4)%4;
 for(let r=0;r<=3;r++)for(let c=0;c<4;c++){
  const x=new V(c*.02,-r*.04,0);
  nodes.push({r,c,x,rest:x.clone(),v:new V()});
 }
 const solver=setup(nodes,nodes.slice(4),index,3,red);
 return {nodes,solver};
}
for(const red of [true,false])for(const side of [-1,1]){
 const {nodes,solver}=grid(red),q=nodes[9],s=q.slip322;
 solver.begin(true);
 s.load=.001;s.normal.set(0,0,1);q.v.set(.3*side,0,.4);
 solver.advance(h);
 const expected=.3-(red?.12:.18)*.001/h;
 assert(Math.abs(q.v.x-expected*side)<1e-10);
 assert.equal(q.v.z,.4);
 const u=s.u.x;
 assert(Math.abs(u-q.v.x*h)<1e-12);
 solver.begin(false);assert.equal(s.u.x,u);assert.equal(s.load,0);
 solver.advance(h);
 assert(s.u.x*side>0&&Math.abs(s.u.x)<Math.abs(u));
 assert(nodes[8].v.x*side>0);
 for(let k=0;k<180;k++){solver.begin(false);solver.advance(h)}
 assert(Math.abs(s.u.x)<.0001);
 solver.begin(true);assert.equal(s.u.lengthSq()+s.v.lengthSq(),0);
 q.v.set(2,0,0);s.base.copy(q.v);s.load=.001;solver.advance(h);
 assert.equal(q.v.x,2);
 s.base.x+=side*.001;s.load=.01;solver.advance(h);
 assert(Math.abs(q.v.x-s.base.x)<1e-10);
 for(const p of nodes.slice(0,4))assert.equal(p.slip322.u.lengthSq(),0);
}
console.log('Both layers: carrier impulse, stick/slip, moving support, tangency, neighbor response, history, release, pins and reset passed');
