"""Regress the near-zero support station with two actual 173 input histories."""
import json
from cloth175 import room,here
from cloth173 import room as reference
from review167 import load
from replay161 import replay

driver="""const THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const smooth26=(a,b,x)=>THREE.MathUtils.smoothstep(x,a,b);
// INSERT
const sample=JSON.parse(require('fs').readFileSync(process.argv[2]));
const outputs=sample.material.map(state=>update(state).draw154.flatMap(face=>face.flatMap(v=>v.toArray())));
const peak=(x,y)=>Math.max(...x.map((v,i)=>Math.abs(v-y[i])));
const [a,b]=sample.material;
const error=peak(outputs[0],outputs[1]);
console.log(sample.motion, 'input (m)',peak(a.pre.flat(),b.pre.flat()),'output (m)',error);
if(process.argv[3]==='check'&&!(error<1e-7))throw Error('Elbow station discontinuity');
"""


def test():
    folder=room/'history'
    folder.mkdir(exist_ok=True)
    program=folder/'compare.cjs'
    program.write_text(driver)
    trace=load(reference/'trace174','result.json')[0]['rows']
    for sample in load(reference/'surface','result.json')['results']:
        if sample['motion'] not in ['chr_run_21','chr_run_22']:
            continue
        k=int(sample['motion'].split('_')[-1])
        sample['material']=[next(m for m in sample['material'] if m['side']=='Right'),trace[k]['material']]
        record=folder/(sample['motion']+'.json')
        record.write_text(json.dumps(sample))
        replay(reference,False,record,program)
        replay(room,True,record,program)


if __name__=='__main__':
    test()
