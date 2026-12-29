// Exercise the same layout, pin, lining, inertia and reset contracts as 424.
const fs = require('node:fs'), path = require('node:path');
const src = fs.readFileSync(path.join(__dirname, 'test424.cjs'), 'utf8');
const test = src.replace("const version='424'", "const version='427'");
if (test === src) throw Error('Missing test kernel selector');
Function('require', '__dirname', test)(require, __dirname);


// Cancellation of the two incident tangents at a return fold must not
// kill the worker. Genuinely collapsed neighbourhoods remain invalid.
const assert = require('node:assert/strict');
const bytes=fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/kernels427/grid427.wasm'));
const k=new WebAssembly.Instance(new WebAssembly.Module(bytes),{env:{angle:Math.atan2}}).exports;
const n=41*57;
const q=new Float64Array(k.memory.buffer,k.ptr415(5),6*n);
for(let f=0;f<2;f++)for(let r=0;r<=40;r++)for(let c=0;c<57;c++){
 const a=r*Math.PI/40;
 q.set([c*.004,.18*Math.cos(a),(f?-1:1)*.06*Math.sin(a)],3*(n*f+r*57+c));
}
const station=20*57+20;
q.copyWithin(3*(station+1),3*(station-1),3*station);
const field=new Float64Array(k.memory.buffer,k.inward419(1,-1),6*n);
for(let i=0;i<field.length;i+=3)assert.ok(Math.abs(Math.hypot(...field.subarray(i,i+3))-1)<1e-8);
q.fill(0);
assert.throws(()=>k.inward419(1,-1),WebAssembly.RuntimeError);
console.log('Turned lining derivative recovered. Collapsed panel rejected.');
