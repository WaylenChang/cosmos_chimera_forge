"""Stage a 66c derivative with identical walk timing and suspension parameters."""
from pathlib import Path
import sys,shutil,json,subprocess
from hashlib import sha256
from motion64 import BASE,edit

source=BASE/'hang61walk66c'
tools=Path(__file__).parent

def build(tag,port):
    if tag not in ('67a','67b','67c','67d'):raise ValueError(tag)
    root=BASE/('hang61walk'+tag)
    read=lambda name:(source/name).read_text(encoding='utf8')
    for role in ('amemori_sumiha','roen','yeh_chengxi'):
        pins=json.loads(read(role+'/served.json'))
        for name,digest in pins.items():
            assert sha256((source/name.replace('-astra_fit','')).read_bytes()).hexdigest()==digest
    s=read('studio.js')
    s=edit(s,'function suspension64(meshes,role,parts,updates,cleanup){',
           (tools/'seat67.js').read_text(encoding='utf8')+'\nfunction suspension64(meshes,role,parts,updates,cleanup,view){')
    s=edit(s,'loads=suspension64(meshes,role,parts,updates,cleanup);','loads=suspension64(meshes,role,parts,updates,cleanup,view);')
    s=edit(s,'set.pieces.push({g,rest:p.clone(),weights});',
           "set.pieces.push({g,basePose:p.clone(),walk:id==='pouch'?seat67(m,p):null,weights});")
    s=edit(s,'for(const {g,rest,weights} of pieces){',"""for(const {g,basePose,walk,weights} of pieces){
    const rest=walk&&view.clip?.name==='chr_walk'?walk:basePose;""")
    s=edit(s,"if(b==='Crystal'||b==='Refraction'){p.y-=.016;p.x+=.005;p.z+=.003}",'')
    s=edit(s,"   if(n==='Tool loop')offset=", """   if(n==='Flash')offset=(p,x,y)=>{
    const w=1-S(1.116,1.22,y);
    p.x-=.009*w;p.z+=.022*w;
   };
   if(n==='Tool loop')offset=""")
    # Keep the upper sling outside the waistband and contour the back arc.
    s=edit(s,'p.y+=.014*underHand;',"""p.y+=.014*underHand;
     p.x+=Math.sign(x)*.015*S(1.032,1.076,y)*(1-S(1.097,1.116,y));
     p.z-=.014*(1-S(-.173,-.113,z))*(1-S(.92,.96,y));""")
    s=edit(s,'  const matrices=new Map();\n  for(const t of targets){',"""  // The sleeve field misses exposed fingers. Add the moving glove surface
  // to the lateral clearance field without modifying the pose or hand.
  if(view.clip.name==='chr_walk')for(const m of meshes){
   if(!m.visible||!m.isSkinnedMesh||m.userData.wardrobeSlot!=='hands'||
      !/^(Knuckle|Fingerless glove|Thumb gusset)/.test(m.userData.name||m.name))continue;
   const p=m.geometry.attributes.position;
   for(let i=0;i<p.count;i++){
    m.boneTransform(i,v.fromBufferAttribute(p,i)).applyMatrix4(m.matrixWorld).sub(center);
    const x=Math.abs(v.x),y=v.y/step+28,z=v.z/step+40;
    if(x<.085||x>.30||y>55)continue;
    const start=v.x>0?N*N:0;
    for(let j=Math.max(0,Math.ceil(y-5));j<=Math.min(N-1,y+5);j++)
     for(let k=Math.max(0,Math.ceil(z-5));k<=Math.min(N-1,z+5);k++){
      const at=start+j*N+k;
      field[at]=Math.min(field[at],x-.013+.00115*((j-y)**2+(k-z)**2));
     }
   }
  }
  const matrices=new Map();
  for(const t of targets){""")
    s=edit(s,'underBand?.027*','underBand?.036*')
    s=edit(s,'smoothstep(station,.782,.895)','smoothstep(station,.763,.855)')
    s=edit(s,'smoothstep(station,1.031,1.087)','smoothstep(station,1.062,1.097)')
    s=s.replace('步行候選 · 66c','步行候選 · '+tag).replace('步行候選 66c','步行候選 '+tag)
    s=edit(s,'const underHand=(1-S(.93,.99,y))', '''const lowCut=asset.outfit.get('bottoms')==='alternate';
     if(lowCut){
      const arc=S(.125,.18,Math.abs(x))*(1-S(.918,.986,y));
      p.x+=Math.sign(x)*.011*arc;p.y+=.016*arc;
     }
     const underHand=(1-S(.93,.99,y))''')
    s=edit(s,'const reserve=underBand?.036*', '''const margin=.036+.010*(1-THREE.MathUtils.smoothstep(station,.915,.981));
    const reserve=underBand?margin*''')
    s=edit(s,'S(.86,.971,y)*(1-S(1.02,1.087,y))','S(.78,.864,y)*(1-S(1.02,1.087,y))')
    if tag=='67d':
        # Leave the forward arc in the original cuff clearance envelope.
        s=edit(s,'const arc=S(.125,.18,Math.abs(x))*(1-S(.918,.986,y));',
               'const arc=S(.125,.18,Math.abs(x))*(1-S(.915,.968,y))*(1-S(-.09,-.012,z));')
        s=edit(s,'const margin=.036+.010*','const margin=.036+.014*')
        s=edit(s,'Math.min(running?.028:pennant?.105:.087,',
               'Math.min(running?.028:pennant?.105:underBand?.104:.087,')
    if tag in ('67c','67d'):
        s=edit(s,'p.x-=.009*w;p.z+=.022*w;', '''const end=1-S(1.09,1.18,y);
    p.x-=.016*w;p.z+=.024*w+.017*end;p.y+=.021*end;''')
    audit=edit(read('audit.js'),"leg:['RightUpperLeg'", "bag:['Chest',[-.115,1.051,.19],[-.14,.17,.31]],leg:['RightUpperLeg'")
    audit=edit(audit,"'hip','front','leg'","'hip','front','leg','bag'")
    root.mkdir()
    for name,data in [('studio.js',s),('audit.js',audit),('stage.json',json.dumps({'port':port})),
                      *[(n,read(n).replace(':18593/',f':{port}/')) for n in ('audit.cjs','verify.cjs')]]:
        (root/name).write_text(data,encoding='utf8')
        if name!='stage.json':subprocess.run(['node','--check',root/name],check=True)
    for path in [*source.glob('*.bin'),*source.glob('*.glb'),source/'original.json']:
        shutil.copyfile(path,root/path.name)

if __name__=='__main__':build(sys.argv[1],int(sys.argv[2]))
