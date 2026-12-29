"""Route the shoulder bands around the 78f cloth without changing motion."""
def revise(s):
    def edit(old,new):
        nonlocal s
        if s.count(old)!=1:
            raise ValueError(old)
        s=s.replace(old,new)
    edit('-.004*facing','-.0045*facing')
    edit('v.addScaledVector(n,delta*blend);','''v.addScaledVector(n,delta*blend);
      // Pad row zero sits on the same shoulder crest as webbing row four.
      if(navy){
       const crest=pad?(1-S(2,5,j)):S(1,3,j)*(1-S(6,9,j));
       v.addScaledVector(n,(pad?.002:.0045)*crest*blend);
      }
      if(role==='roen'&&!pad){
       v.x-=Math.sign(v.x)*.004*S(14,16,j)*(1-S(18,21,j));
       v.z+=.004*S(25,27,j)*(1-S(29,31,j));
      }''')
    edit("if(role==='roen'&&/^(Windbreaker|Jersey)/.test(name(m))&&q.y>1.389){", """if(navy&&name(m)==='Blouse'&&q.y>1.315){
      const w=S(.034,.068,Math.abs(q.x))*(1-S(.127,.15,Math.abs(q.x)))*(1-S(.032,.078,Math.abs(q.z)));
      const cap=1.37-.7*q.z*q.z;
      const d=w*Math.min(.013,Math.max(0,q.y-cap));
      if(d>best){best=d;delta.set(0,-d,0)}
     }
     if(role==='roen'&&/^(Windbreaker|Jersey)/.test(name(m))&&q.y>1.389){""")
    edit('f.sleeve=/^(Balloon sleeve|Puffed cotton)/','f.sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/')
    edit('const sleeve=/^(Balloon sleeve|Puffed cotton)/','const sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/')
    edit("const push=Math.min(.012,depth)*mask", "const push=Math.min(navy?.016:.012,depth)*mask")
    edit('const dx=sign*((sign<0?.014:.005)*crown-.0045*facing);',"""const neck=pad?S(6,11,j)*(1-S(13,17,j)):S(26,30,j)*(1-S(32,36,j));
      const dx=sign*((sign<0?.014:.005)*crown-.0045*facing+(sign>0?.006:0)*neck);""")
    # With both arms forward, the facings lie under the band. A swinging
    # sleeve in a stride should remain a lateral obstacle instead.
    edit('const ray=new T.Ray(),hit=new V(),tmp=new V(),up=new V();',"""const ray=new T.Ray(),hit=new V(),tmp=new V(),up=new V();
  let reach=0;
  function armReach(){
   if(!rain)return 0;
   const bones=meshes.find(m=>m.skeleton).skeleton.bones;
   const bone=n=>bones.find(b=>b.name===n);
   const inv=bone('UpperChest').getWorldQuaternion(new T.Quaternion()).invert();
   const forward=side=>bone(side+'LowerArm').getWorldPosition(new V())
    .sub(bone(side+'UpperArm').getWorldPosition(new V())).normalize().applyQuaternion(inv).z;
   return S(.22,.62,Math.min(forward('Left'),forward('Right')));
  }""")
    edit('for(const o of cloth)if(o.pressed&&o.rest){','reach=armReach();\n   for(const o of cloth)if(o.pressed&&o.rest){')
    edit('if(f.sleeve&&v.y<1.29)', 'if(f.sleeve&&v.y<1.29-.31*reach)')
    edit('-.0045*facing+(sign>0?.006:0)*neck','-(.0045+.0065*reach)*facing+(sign>0?.006:0)*neck*(1-reach)')
    edit('.0056+.002*S(11,15,j)', '.0056+(.002+.003*reach)*S(11,15,j)')
    edit('const sleeve=/^(Balloon sleeve|Puffed cotton|Shoulder facing)/.test(name(m));', 'const sleeve=reach<.5&&/^(Balloon sleeve|Puffed cotton|Shoulder facing)/.test(name(m));')
    return s


def cover(s):
    def edit(a,b):
        nonlocal s
        if s.count(a)!=1:
            raise ValueError(a)
        s=s.replace(a,b)
    edit('const w=S(.018,.057,u)*(1-S(.155,.195,u))','const w=(navy&&loaded?S(.044,.071,u):S(.018,.057,u))*(1-S(.155,.195,u))')
    edit('  if(!loaded)return;\n  let high=0;',"""  if(loaded&&navy){
   // Evaluate the braid at the actual deformed collar triangles.
   const panels=refs.filter(o=>o.cover);
   const sheet=panels.find(o=>o.p.count===2725).p;
   const point=(r,c)=>new V().fromBufferAttribute(sheet,25*r+c);
   // Keep the sewn inner rail at the neck instead of pulling it up with the pad.
   for(let i=0;i<=108;i++){
    const turn=Math.min(i,108-i)/54;
    const w=S(.26,.51,turn)*(1-S(.8,.98,turn));
    for(let j=0;j<=24;j++){
     const p=point(i,j),ease=w*(1-S(0,10,j));
          const lip=S(.31,.44,turn)*(1-S(.59,.72,turn))*S(11,24,j);
     p.x=p.x*(1-.24*ease)+Math.sign(p.x)*.016*lip;
     p.z*=1+.055*ease;
     p.y+=.0045*ease-.007*lip;
     sheet.setXYZ(i*25+j,p.x,p.y,p.z);
    }
   }
   panels.find(o=>o.p===sheet).m.geometry.computeVertexNormals();
   const stripes=panels.filter(o=>o.p.count===327);
   if(stripes.length!==2)throw Error('Sailor stripes');
   for(const [id,{p,m}] of stripes.entries()){
    const [start,end]=id?[.91,.937]:[.815,.87];
    for(let i=0;i<109;i++)for(let j=0;j<3;j++){
     const c=24*(start+(end-start)*j/2),k=Math.floor(c);
     const v=point(i,k).lerp(point(i,k+1),c-k);
     const n=new V(0,v.y-origin,v.z).normalize();
     v.addScaledVector(n,.0017);
     p.setXYZ(3*i+j,v.x,v.y,v.z);
    }
    p.needsUpdate=true;m.geometry.computeVertexNormals();
   }
  }
  if(!loaded)return;
  let high=0;""")
    return s
