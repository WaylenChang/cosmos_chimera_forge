"""Stage a separate walk study from the complete 64a playback receipt."""
import json, shutil, subprocess, sys
from pathlib import Path
from motion64 import BASE, dest as source, edit
import watch_hang61 as check

def build(tag,port):
    assert tag in ('65e','65f')
    check.check(source)
    assert set(check.ledger(source))==check.expected
    dest=BASE/('hang61walk'+tag)
    s=(source/'studio.js').read_text(encoding='utf8')
    layer=Path(__file__).with_suffix('.js').read_text(encoding='utf8')
    s=edit(s,'function update26(view,time,role){',layer+'\nfunction update26(view,time,role){\n view.fabric26?.walk?.restore();')
    s=edit(s,' state.tailor.finish();',""" state.tailor.finish();
 if(view.clip?.name==='chr_walk')(state.walk??=walk65(view,role)).draw();""")
    s=edit(s,'function release26(view){','function release26(view){\n view.fabric26?.walk?.dispose();')
    s=s.replace('動態候選 · 64a','步行候選 · '+tag).replace('動態候選 64a','步行候選 '+tag)
    s=edit(s,'function skirt56(view,meshes,parts,cleanup){','function skirt56(view,meshes,parts,cleanup,walk65){')
    s=edit(s,'?skirt56(view,meshes,parts,cleanup):null','?skirt56(view,meshes,parts,cleanup,walk65):null')
    s=edit(s,' const N=80,step=.009,field=',""" walk65(view,'amemori_sumiha',targets);
 const N=80,step=.009,field=""")
    s=edit(s,'   let bones=matrices.get(m.skeleton);',"""   if(t.walkOffset&&view.clip.name==='chr_walk'){
    for(let i=0;i<p.count;i++){
     v.fromBufferAttribute(p,i);
     t.walkOffset(v,v.x,v.y,v.z);
     p.setXYZ(i,v.x,v.y,v.z);
    }
    t.dirty=true;
   }
   let bones=matrices.get(m.skeleton);""")
    if tag=='65f':
        # Reserve the depth of the outer band where the moving sleeve compresses
        # multiple layers against the same lateral boundary.
        s=edit(s,'   const pennant=/^Pennant/', '''   const underBand=view.clip.name==='chr_walk'&&/^Knife pleat/.test(m.userData.name||m.name);
   const pennant=/^Pennant/''')
        s=edit(s,'const depth=x-bound+(pennant?.023:0);','''const station=p.getY(i);
    const reserve=underBand?.022*THREE.MathUtils.smoothstep(station,.875,.969)*
     (1-THREE.MathUtils.smoothstep(station,1.031,1.087))*THREE.MathUtils.smoothstep(x,.103,.142):0;
    const depth=x-bound+(pennant?.023:reserve);''')
    runner=(source/'audit.cjs').read_text(encoding='utf8').replace(':18584/',f':{port}/')
    runner=edit(runner,"['chr_idle','chr_walk','chr_run'].includes(cat[i][1])","cat[i][1]==='chr_walk'")
    runner=edit(runner,'order.length!==3','order.length!==1')
    audit=(source/'audit.js').read_text(encoding='utf8')
    audit=edit(audit,"['face','back','profile']","['face','back','profile','hip','front']")
    dest.mkdir()
    for name,data in [('studio.js',s),('audit.js',audit),('audit.cjs',runner),('stage.json',json.dumps(dict(port=port)))]:
        (dest/name).write_text(data,encoding='utf8')
        if name!='stage.json':subprocess.run(['node','--check',dest/name],check=True)
    for path in [*source.glob('*.bin'),*source.glob('*.glb'),source/'original.json']:
        shutil.copyfile(path,dest/path.name)
    (dest/'verify.cjs').write_bytes((source/'verify.cjs').read_bytes().replace(b':18584/',f':{port}/'.encode()))

if __name__=='__main__':build(sys.argv[1],int(sys.argv[2]))
