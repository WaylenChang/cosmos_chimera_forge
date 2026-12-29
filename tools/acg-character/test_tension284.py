"""Verify the same compiled tension gate on both panels and both strain signs."""
from cloth284 import room,wasm97
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess

def check(folder=room):
    src=(folder/'weave.c').read_text()
    with TemporaryDirectory(dir=folder) as tmp:
        d=Path(tmp)
        (d/'probe.c').write_text(src+'''
int test(int f,int row,double factor){
 side=f;
 for(int k=0;k<N;k++){
  double x=.005*(k%W);
  pattern179[f][k]=(V){x,.012*(k/W),0};
  data.p[k]=(V){x*(k/W==row?factor:1),.012*(k/W),0};
 }
 return tension284();
}
''')
        subprocess.run([wasm97.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding','-nostdlib','-O3','-ffp-contract=off','-fno-builtin','-Wl,--no-entry,--export=test,--strip-debug','-o','probe.wasm','probe.c'],cwd=d,check=True)
        subprocess.run(['node','-e',"""
const {test}=new WebAssembly.Instance(new WebAssembly.Module(require('fs').readFileSync('probe.wasm'))).exports;
for(const panel of [0,1])for(let r=0;r<41;r++)for(const factor of [.7,1,1.03999,1.04001,1.5]){
 const expected=Number(r!==0&&r!==40&&factor>1.04);
 require('assert').strictEqual(test(panel,r,factor),expected);
}
console.log('410 compiled tension checks passed');
"""],cwd=d,check=True)

if __name__=='__main__':check()
