"""Check symmetry, positive work and boundary conditions on the compiled solver."""
from cloth260 import room,wasm97
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import numpy as np


def check(room=room):
    src=(room/'weave.c').read_text()
    with TemporaryDirectory(dir=room) as tmp:
        folder=Path(tmp)
        source=folder/'test.c'
        source.write_text(src+"""
double test(void){
 for(int r=0;r<H;r++){
  warp182[r*W]=data.p[r];
  contact182[r*W]=data.p[H+r];
 }
 double work=response260(0,warp182,tmp);
 for(int r=0;r<H;r++)data.p[r]=tmp[r*W];
 return work;
}
""")
        subprocess.run([wasm97.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding','-nostdlib','-O3','-ffp-contract=off','-fno-builtin','-Wl,--no-entry,--export=buffer,--export=test,--strip-debug','-o','test.wasm',source],cwd=folder,check=True)
        rng=np.random.default_rng(260)
        batches=rng.normal(size=(32,3,41,3))
        n=batches[:,2]
        n/=np.maximum(1,np.linalg.norm(n,axis=-1,keepdims=True))
        n[0]=0
        data=np.stack([batches[:,0],n,batches[:,1],n],axis=1)
        program="""
const fs=require('node:fs');
const api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync('test.wasm'))).exports;
const buf=new Float64Array(api.memory.buffer,api.buffer(0),246);
const raw=fs.readFileSync(0);
for(let i=0;i<raw.length;i+=246*8){
 buf.set(new Float64Array(raw.buffer,raw.byteOffset+i,246));
 const work=api.test();
 process.stdout.write(Buffer.from(new Float64Array([work,...buf.slice(0,123)]).buffer));
}
"""
        raw=subprocess.run(['node','-e',program],input=data.tobytes(),stdout=subprocess.PIPE,cwd=folder,check=True).stdout
        out=np.frombuffer(raw,dtype='float64').reshape(32,2,124)
        assert (out[:,:,0]>0).all()
        response=out[:,:,1:].reshape(32,2,41,3)
        assert not response[:,:,[0,-1]].any()
        def project(x):
            return x-n[:,None]*(x*n[:,None]).sum(axis=-1,keepdims=True)
        op=np.eye(39)*7-3*(np.eye(39,k=1)+np.eye(39,k=-1))
        expected=np.zeros_like(response)
        expected[:,:,1:-1]=np.linalg.solve(op,project(batches[:,:2])[:,:,1:-1])
        np.testing.assert_allclose(response,project(expected),atol=1e-12)
        work=np.einsum('nijk,nljk->nil',response,batches[:,:2])
        np.testing.assert_allclose(work,work.transpose(0,2,1),atol=1e-12)
        np.testing.assert_allclose(work.diagonal(axis1=1,axis2=2)+1e-12,out[:,:,0],atol=1e-12)
        print('64 compiled responses matched independent dense solutions')


if __name__=='__main__':
    check()
