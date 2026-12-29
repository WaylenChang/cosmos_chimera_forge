"""Replay actual post-skinning panels, independently checking every pitch and gap."""
from report289 import *
from pathlib import Path
import subprocess
here=Path(__file__).parent


def probe(folder=room,clip='chr_run',version=289):
    data=json.loads(gzip.decompress((folder/'lower289'/clip/'walls.json.gz').read_bytes()))
    js="""
const fs=require('fs'),THREE=require('./vendor/three.min.js'),V=THREE.Vector3;
const data=JSON.parse(fs.readFileSync(0));
const rows=x=>x.map(p=>new V(...p));
const output={};
for(const s of data.results)for(const [name,points] of Object.entries(s.walls)){
 const {width,rest}=data.cuts[name],n=points.length/2;
 for(const k of [0,2,8,24]){
  const p=rows(points.slice(0,n)),cut=rows(rest.slice(0,n));
  if(k)weft289(p,cut,width,k);
  output[[s.j,name,k].join(':')]=p.map(q=>q.toArray());
 }
}
console.log(JSON.stringify(output));
"""
    run=subprocess.run(['node','-e',js+(here/f'weft{version}.js').read_text()],input=json.dumps(data).encode(),stdout=subprocess.PIPE,check=True)
    output=json.loads(run.stdout)
    rows={}
    for s in data['results']:
        for name,info in data['cuts'].items():
            w=info['width']
            p=np.array(s['walls'][name]).reshape(2,-1,w,3)
            q=np.array(info['rest']).reshape(p.shape)
            for k in [0,2,8,24]:
                x=np.array(output[f"{s['j']}:{name}:{k}"]).reshape(p[0].shape)
                delta=x-p[0]
                new=p+delta
                assert np.max(abs(norm(np.diff(x,axis=0))[1:]-norm(np.diff(q[0],axis=0))[1:]))<1e-6
                assert np.allclose(norm(new[1]-new[0]),norm(p[1]-p[0]))
                rows.setdefault(k,[]).append([*metrics(q,new),1000*norm(delta).max()])
    for k,samples in rows.items():
        a=abs(np.array(samples))
        print(k,'max',a.max(axis=0).round(3),'mean',a.mean(axis=0).round(3))
    return rows


if __name__=='__main__':probe()
