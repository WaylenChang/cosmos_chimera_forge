"""Check compiled binding reactions against virtual work at frozen mobility."""
from cloth281 import room,wasm97
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import subprocess


def check(room=room,graded=False):
    src=(room/'weave.c').read_text()
    a=src.index("   // Add the binding's internal")
    b=src.index('  }\n  for(int i=W;i<N-W;i++){\n   warp182',a)
    with TemporaryDirectory(dir=room) as tmp:
        folder=Path(tmp)
        source=folder/'test.c'
        source.write_text(src+"""
void test(int c){
 V *p=data.p;
 for(int j=H-1;j>=0;j--){
  p[j*W+c]=p[j];
  delta[j*W+c]=(V){0};
 }
 for(int i=W+c;i<N-W;i+=W){
"""+src[a:b]+"""
 }
 for(int j=0;j<H;j++)p[j]=delta[j*W+c];
}
""")
        subprocess.run([wasm97.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding','-nostdlib','-O3','-ffp-contract=off','-fno-builtin','-Wl,--no-entry,--export=buffer,--export=test,--strip-debug','-o','test.wasm',source],cwd=folder,check=True)
        rng=np.random.default_rng(281)
        x=np.cumsum(.01*rng.normal(size=(64,41,3)),axis=1)
        v=rng.normal(size=x.shape)
        v[:,[0,-1]]=0
        js="""
const fs=require('node:fs'),api=new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync('test.wasm'))).exports;
const buf=new Float64Array(api.memory.buffer,api.buffer(0),123);
const raw=fs.readFileSync(0);
for(let i=0;i<raw.length;i+=123*8)for(const c of [51,52,56]){
 buf.set(new Float64Array(raw.buffer,raw.byteOffset+i,123));api.test(c);
 process.stdout.write(Buffer.from(buf.slice().buffer));
}
"""
        raw=subprocess.run(['node','-e',js],input=x.tobytes(),stdout=subprocess.PIPE,cwd=folder,check=True).stdout
        result=np.frombuffer(raw,dtype='float64').reshape(64,3,41,3)
        assert not result[:,0].any() and not result[:,:,[0,-1]].any()
        np.testing.assert_allclose(result[:,1],result[:,2]*(.2 if graded else 1),atol=1e-14)
        pitch2=(np.diff(x,axis=1)**2).sum(axis=-1)
        factor=3/(1/pitch2[:,1:]+1/pitch2[:,:-1])
        def energy(y):
            t=np.diff(y,axis=1)
            t/=np.linalg.norm(t,axis=-1,keepdims=True)
            return (factor*(1-(t[:,1:]*t[:,:-1]).sum(axis=-1))).sum(axis=1)
        h=1.e-8
        expected=(energy(x-h*v)-energy(x+h*v))/(2*h)
        np.testing.assert_allclose((result[:,2]*v).sum(axis=(1,2)),expected,atol=3e-9,rtol=2e-7)
        print('64 virtual work checks, both tape margins, free silk and fixed ends passed')


if __name__=='__main__':check()
