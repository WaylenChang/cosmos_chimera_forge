"""Offer an explicit four-second full-geometry preview beside live playback."""
from wasm98 import HERE, BASE, ROLES
import wasm97
import hashlib
import subprocess
import sys
import shutil

SRC=BASE/'rain82perf99'
DST=BASE/'rain82perf100'


def build():
    DST.mkdir(exist_ok=True)
    src=(SRC/'studio.js').read_bytes()
    if hashlib.sha256(src).hexdigest()!='dcfbd0bcde716e307bf4e91faf24c20f743318681b1f6cfa45bffaa36c79cd7f':
        raise ValueError('Unexpected 99 player')
    for role in ROLES:
        file=role+'.glb'
        if not (DST/file).exists():
            shutil.copyfile(SRC/file,DST/file)
        if (SRC/file).read_bytes()!=(DST/file).read_bytes():
            raise ValueError(file)
    text=src.decode()
    def before(a,b):
        nonlocal text
        if text.count(a)!=1:
            raise ValueError(a)
        text=text.replace(a,b+'\n'+a)
    before(' draw=function(now){\n  const v=views[0];',(HERE/'preview100.js').read_text(encoding='utf8'))
    before('  if(!supported(v)){\n   stop();current=null;', '''  button.hidden=!supported(v)||window.freeze||Number($('playRate')?.value||1)!==1;
  if(preview){
   frame=requestAnimationFrame(draw);
   try{preview.step()}catch(error){window.preview100.failure=String(error);finishPreview();throw error}
   return;
  }''')
    (DST/'studio.js').write_bytes(text.encode())
    (DST/'verify.cjs').write_bytes((SRC/'verify.cjs').read_bytes().replace(b'18900/',b'18901/'))
    (DST/'stage.json').write_text('{"port":18901}')
    subprocess.run(['node','--check',DST/'studio.js'],check=True)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=DST
        wasm97.serve()
    else:
        build()
