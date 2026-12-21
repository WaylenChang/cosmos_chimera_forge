"""Build a separate motion candidate against the verified 63c viewer."""
from pathlib import Path
import json, shutil, subprocess
from fit_release import BASE, SOURCE, DEST, verify

tools = Path(__file__).parent
control = BASE / "hang61motion64base"
dest = BASE / "hang61motion64a"
port = 18584

def edit(s, old, new):
    if s.count(old) != 1:
        raise ValueError(old)
    return s.replace(old, new)

def prepare_control():
    """Rebuild the audit fixtures only in a fresh workspace."""
    src = BASE / 'hang61a'
    audit = (src / 'audit.js').read_text(encoding='utf8')
    for old,new in [('Lantern|','Dapple|Holder|Pocket binding|Pocket flap|Lantern|'),
                    ('Map wallet|','Map flap|Map keeper|Pouch mount|Netting|Satchel|Map wallet|'),
                    ('Zip pull|','Loop|Zip pull|')]:
        audit = edit(audit,old,new)
    runner = (src / 'audit.cjs').read_text(encoding='utf8').replace(':18569/',':18581/')
    control.mkdir()
    for path in [*SOURCE.glob('*.bin'),*DEST.glob('*.glb'),SOURCE/'original.json',DEST/'studio.js']:
        shutil.copyfile(path,control/path.name)
    (control/'audit.cjs').write_text(runner,encoding='utf8')
    (control/'audit.js').write_text(audit,encoding='utf8')

def build():
    verify()
    if not control.exists():
        prepare_control()
    s = (DEST / 'studio.js').read_text(encoding='utf8')
    js = (tools / 'suspension64.js').read_text(encoding='utf8')
    press = 'const press56=role==="amemori_sumiha"?skirt56(view,meshes,parts,cleanup):null;'
    s = edit(s,press,'')
    s = edit(s,'function prepare26(',js+'\nfunction prepare26(')
    s = edit(s,' // Closed keeper around', ' const loads=suspension64(meshes,role,parts,updates,cleanup);\n '+press+'\n // Closed keeper around')
    s = edit(s,'return {chains,finish()', 'return {loads,chains,finish()')
    # Pressure reads the animated cloth buffers each frame. Keep rigid shells intact.
    s = edit(s,"m.userData.wardrobeSlot==='bottoms').map(m=>{",
        "m.userData.wardrobeSlot==='bottoms'&&!/^(Pocket game|Key|D pad|Tab|Screen)/.test(m.userData.name||m.name)).map(m=>{")
    s = edit(s,'for(const t of targets)if(t.dirty){','for(const t of targets)if(t.dirty||t.source.attributes.position.version){')
    s = edit(s,'if(!live)t.geo.computeVertexNormals();','t.geo.computeVertexNormals();')
    s = edit(s,'s.speed.addScaledVector(acceleration,-h*.62)', '''if(s.hair){
     // Rest shape includes gravity at bind. Only add the change due to head tilt.
     const load=new V(0,-1,0).sub(new V(0,-1,0).transformDirection(frame));
     s.speed.addScaledVector(load,4.9*h).addScaledVector(velocity,-2.1*h);
    }
    s.speed.addScaledVector(acceleration,-h*.62)''')
    s = edit(s,'if(reset)moving=false;', 'if(reset){moving=false;velocity.setScalar(0)}')
    s = edit(s,'.addScaledVector(accel,-.032*(1-seam));','.addScaledVector(velocity,-.078*(1-seam)).addScaledVector(accel,-.032*(1-seam));')
    s = edit(s,'v.x-=base===\'Pouch mount\' ? .012:.025','v.x-=(base===\'Pouch mount\'? .018:.039)')
    s = edit(s,'v.x-=.019;v.z+=.083','v.x-=.031;v.z+=.098')
    s = edit(s,'v.x-=.013','v.x-=.023')
    s = edit(s,'v.x+=.013*w;v.z+=.012*w','v.x+=.020*w;v.z+=.019*w')
    s = edit(s,'front=S(-.035,.083,v.z)','front=S(-.015,.083,v.z)')
    s = edit(s,'v.y+=.014*(1-front)','v.y+=.025*(1-front)')
    s = edit(s,'front,.021*smooth26(0,.56,j/count)','front,.028*smooth26(0,.44,j/count)')
    s = s.replace('本機 Release · 63c','動態候選 · 64a').replace('Release 63c ·','動態候選 64a ·')
    audit = (control/'audit.js').read_text(encoding='utf8')
    audit = edit(audit,'const fit=[],tex=[]','const peaks={},fit=[],tex=[]')
    audit = edit(audit,'pose(i*D/steps);','''pose(i*D/steps);
    for(const [key,g] of v.fabric26.tailor.loads){
     if(!Number.isFinite(g.angle.length()))throw Error(key);
     peaks[key]=Math.max(peaks[key]||0,g.angle.length());
    }''')
    audit = edit(audit,'return {fit,tex,role','return {peaks,fit,tex,role')
    runner = (control/'audit.cjs').read_text(encoding='utf8').replace(':18581/',f':{port}/')
    dest.mkdir()
    for name,data in [('studio.js',s),('audit.js',audit),('audit.cjs',runner),('stage.json',json.dumps(dict(port=port)))]:
        (dest/name).write_text(data,encoding='utf8')
        if name!='stage.json':
            subprocess.run(['node','--check',dest/name],check=True)
    for path in [*SOURCE.glob('*.bin'),*DEST.glob('*.glb'),SOURCE/'original.json',DEST/'verify.cjs']:
        if path.name=='verify.cjs':
            (dest/path.name).write_bytes(path.read_bytes().replace(b':18581/',b':18584/'))
        else:shutil.copyfile(path,dest/path.name)

if __name__=='__main__':
    build()
