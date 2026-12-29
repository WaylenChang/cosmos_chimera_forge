"""Cross-check the full survey against independent mounted geometry readings."""
from survey294 import verify,room,readings
import sys
if sys.argv[1:]==['307']:
    from survey307 import verify,room
from report292 import read,measure,clips,np
import json,subprocess
verify()
program="""
const fs=require('fs'),T=require('./vendor/three.min.js'),V=T.Vector3;
const data=JSON.parse(fs.readFileSync(0)),source=fs.readFileSync(process.argv[1],'utf8');
const metrics=Function('V','const a=new V(),b=new V(),inside=new V();'+source.slice(source.indexOf(' const bottomCuts='),source.indexOf(' // Sample both rendered rails'))+source.slice(source.indexOf(' const cache294='),source.indexOf(' for(const [id,c] of clips.slice'))+';return bottoms=>({bottoms:bottomMetrics(bottoms),waist:waist294(bottoms)})')(V);
const attribute=pts=>new T.BufferAttribute(Float64Array.from(pts.flat()),3);
const rows=data.results.map(s=>metrics(Object.entries(data.cuts).map(([name,r])=>({mesh:{
 name,userData:{studyPart:r.part},geometry:{index:{array:r.indices},attributes:{position:attribute(s.walls[name])},userData:{cut156:attribute(r.rest)}},
 boneTransform:(i,p)=>p,matrixWorld:new T.Matrix4()
}}))));
console.log(JSON.stringify(rows));
"""
for c in clips:
    data=read(room,c)
    run=subprocess.run(['node','-e',program,room/'coverage.js'],input=json.dumps(data).encode(),stdout=subprocess.PIPE,check=True)
    for s,row in zip(data['results'],json.loads(run.stdout),strict=True):
        v=np.array([values for k,values in readings(row)])
        expected=measure(data,s)
        np.testing.assert_allclose(v[:,:4].max(axis=0),expected[:4],atol=1e-7)
        np.testing.assert_equal(v[:,4:6].sum(axis=0),expected[6:8])
    print(c,'matched')
