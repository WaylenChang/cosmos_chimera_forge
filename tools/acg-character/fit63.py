"""Focused open-front fitting on the 62e viewer."""
from pathlib import Path
from fitting_remount import with_remount
import sys,subprocess,shutil,json
root=Path(__file__).resolve().parents[2]/'Art/_incoming/astraArt18/fitting'
src=root/'hang61fit62e'
dest=root/sys.argv[1]
port=int(sys.argv[2])
if dest.parent!=root or not dest.name.startswith('hang61fit63') or not 1024<=port<=65535: raise ValueError(dest)
def edit(s,a,b):
    if s.count(a)!=1:raise ValueError(a)
    return s.replace(a,b)
def read(name):return (src/name).read_text(encoding='utf8')
s=read('studio.js')
s=edit(s,'function tailor27(',Path(__file__).with_name('front63.js').read_text(encoding='utf8')+'\nfunction tailor27(')
line=' harness36(view,role,meshes,parts,cleanup,updates);'
s=edit(s,line," const band63=role==='yeh_chengxi'?front63(find,cleanup):null;\n"+line+"\n band63?.();")
s=edit(s,'if(!openJacket&&y>hem',"""const openFront=yeh&&outer&&!middle&&y<1.30&&x<.081&&p[a+2]+p[b+2]+p[c+2]>0;
    if(!openJacket&&!openFront&&y>hem""")
a=read('audit.js')
a=edit(a,'[0,1.113,.04],[0,0,.80]','[0,1.207,.04],[0,0,.96]')
a=edit(a,'[0,1.10,.04],[.42,.10,.56]','[0,1.197,.04],[.33,.07,.70]')
a=edit(a,'    fit.push({mode,time,start,gap,seen',"""    let widths=[];
    const shirt=get('Blouse'),band=get('Selvedge');
    if(shirt){
     if(!band||band.geometry.attributes.position!==shirt.geometry.attributes.position)throw Error('Detached trim');
     const point=i=>shirt.boneTransform(i,new V().fromBufferAttribute(shirt.geometry.attributes.position,i)).applyMatrix4(shirt.matrixWorld);
     widths=[10,16,18,21].map(r=>1000*point(96*r+1).distanceTo(point(96*r+95)));
     if(!widths.every(w=>w>0&&Number.isFinite(w)))throw Error('Collapsed front');
    }
    fit.push({mode,time,start,gap,widths,seen""")
dest.mkdir()
for f in src.iterdir():
    if f.suffix in ('.bin','.glb') or f.name=='original.json':shutil.copyfile(f,dest/f.name)
a=with_remount(a)
for f,data in [('studio.js',s),('audit.js',a),('audit.cjs',read('audit.cjs')),('verify.cjs',read('verify.cjs'))]:
    if f.endswith('cjs'):data=edit(data,':18577/',f':{port}/')
    (dest/f).write_text(data,encoding='utf8')
    subprocess.run(['node','--check',dest/f],check=True)
(dest/'stage.json').write_text(json.dumps(dict(port=port)))

