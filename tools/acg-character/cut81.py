"""Collar shaping shared by both equipment states."""
def revise(s):
    def edit(a,b):
        nonlocal s
        if s.count(a)!=1:raise ValueError(a)
        s=s.replace(a,b)
    edit("   }else if(/^(Monitor|Headband)", """   }else if(/^(Windbreaker|Storm guard|Edge stitch|Zipper tape|Cord|Crimp)([.]|$)/.test(n)){
    reshape(m,v=>{
     const x=Math.abs(v.x),upper=S(1.327,1.421,v.y),front=S(.018,.088,v.z);
     const throat=upper*(1-S(.061,.148,x));
     v.y-=throat*(.003+.010*front);
     v.z-=throat*(.009*front-.003*(1-S(-.08,-.025,v.z)));
     v.x*=1-.035*throat;
     if(/^(Cord|Crimp)/.test(n))v.z-=.005;
    });
   }else if(/^(Monitor|Headband)""")
    edit('v.y-=rear*(.006+.036*high)+.009*front;',"""v.y-=rear*(.009+.040*high)+.009*front;
     const fold=S(1.30,1.42,v.y)*(1-S(.062,.155,Math.abs(v.x)));
     v.y-=.018*front*fold;
     v.z+=.003*rear-.008*front*fold;
     v.x*=1-.025*fold;""")
    edit('v.y-=neck*.012;', """v.y-=neck*.012;
     const front=S(.018,.088,v.z),w=S(1.327,1.421,v.y)*(1-S(.061,.148,Math.abs(v.x)));
     v.y-=w*(.005+.014*front);
     v.z-=w*(.013*front-.005*(1-S(-.08,-.025,v.z)));
     v.x*=1-.046*w;""")
    edit('p.x*(1+.125*ease),p.y+.004*ease,p.z*(1+.065*ease)','p.x*(1-.080*ease),p.y+.002*ease,p.z*(1+.012*ease)')
    edit('v.x*=1-.035*neck;',"""const rim=S(1.394,1.433,v.y);
    v.x*=1-.035*neck-.065*rim;
    v.z+=.006*rim*(1-S(-.04,.01,v.z));
    v.y-=.004*rim;
    v.z-=.003*S(.069,.107,v.z)*(1-S(1.304,1.357,v.y));""")
    edit('const lift=.0008*','const lift=-.001*')
    edit('v.y-=.006*edge*shoulder;',"""v.y-=.007*edge*shoulder;
    v.z-=.0025*S(.63,.78,angle)*(1-S(.50,.85,t));
    v.z+=.002*S(.62,.74,angle)*(1-S(.8,.91,angle))*edge-.004*S(.86,.97,angle);
    v.z-=.003*S(.16,.28,angle)*(1-S(.36,.43,angle))*edge;""")
    edit('base+.26*(e+Math.hypot(e,.005))','base+(navy?.21:.25)*(e+Math.hypot(e,.004))')
    edit('  if(!loaded)return;',"""  if(navy){
   // Bind both trim rails to the final panel instead of fitting three independent surfaces.
   const panel=refs.find(o=>o.cover&&o.p.count===2725);
   const sheet=panel.p,normal=panel.m.geometry.attributes.normal;
   const point=(buf,i)=>new V().fromBufferAttribute(buf,i);
   for(const [id,{m,p}] of refs.filter(o=>o.cover&&o.p.count===327).entries()){
    const [start,end]=id?[.91,.937]:[.815,.87];
    for(let i=0;i<109;i++)for(let j=0;j<3;j++){
     const c=24*(start+(end-start)*j/2),k=Math.floor(c),at=i*25+k;
     const lerp=buf=>point(buf,at).lerp(point(buf,at+1),c-k);
     const v=lerp(sheet),n=lerp(normal).normalize();
     v.addScaledVector(n,n.dot(new V(0,v.y-origin,v.z))<0?-.0015:.0015);
     p.setXYZ(3*i+j,v.x,v.y,v.z);
    }
    p.needsUpdate=true;m.geometry.computeVertexNormals();
   }
  }
  if(!loaded)return;""")
    return s
