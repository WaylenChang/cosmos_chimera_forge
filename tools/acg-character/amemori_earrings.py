"""Pin the C150 braided earrings to the visible studs in the fitting lab."""


def fit_earrings(player):
    def replace(old, new):
        nonlocal player
        if player.count(old) != 1:
            raise ValueError(f"Unexpected earring hook: {old[:60]}")
        player = player.replace(old, new)

    # The legacy fit rotated only the braid around an unrelated point above the ear.
    # Each wardrobe mesh is weighted entirely to Head in the pinned C150 input.
    start = player.index(
        "   if(slot==='ear'&&['Braided drop','Tip'].includes(base))\n    place61"
    )
    end = player.index("   if(slot==='bottoms'", start)
    replace(
        player[start:end],
        """   if(ear152 && slot==='ear' && ['Piercing','Braided drop','Tip'].includes(base)){
    const center=earCenter152(m);
    const side=Math.sign(center.x);
    const target=new V(side*.091,1.444,.014);
    const order=Number(n.split('.')[1]||0)%7;
    // Keep the small alternation of the braid around a vertical centreline.
    if(base==='Braided drop'){
     target.y-=.008+.0058*order;
     if(order>0 && order<6)target.x+=side*(order%2?-.00155:.00155);
    }else if(base==='Tip')target.y-=.049;
    const shift=target.sub(center);
    place61(m,v=>v.add(shift));
   }else """
        + player[start:end].lstrip(),
    )
    replace(
        "function mount85(view,state){",
        """function earCenter152(mesh){
 const p=mesh.geometry.attributes.position,point=new THREE.Vector3(),center=new THREE.Vector3();
 for(let i=0;i<p.count;i++)center.add(point.fromBufferAttribute(p,i));
 return center.divideScalar(p.count);
}
function mount85(view,state){""",
    )
    replace(
        "   add(m,'ear'+side,base==='Braided drop'&&id%7===0,.061,18,.023);",
        """   const key='ear'+side;
   if(ear152){
    // Small-angle pendulum. The effective length is measured to the swinging mass,
    // not the gold tip. Reuse the same time integration and resets as other trim.
    const length=.032;
    add(m,key,base==='Braided drop'&&id%7===0,length,Math.sqrt(9.81/length),.010);
    const group=groups.get(key);
    if(!group.stud){
     const name=side?'Piercing.001':'Piercing';
     const stud=view.meshes.find(({mesh})=>mesh.userData.wardrobeSlot==='ear' && mesh.userData.name===name)?.mesh;
     if(!stud || stud.skeleton!==m.skeleton)throw Error('Unmatched ear stud '+name);
     group.stud={m:stud,g:stud.geometry,center:earCenter152(stud)};
    }
   }else add(m,key,base==='Braided drop'&&id%7===0,.061,18,.023);""",
    )
    replace(
        "    origin.setScalar(0);axis.setScalar(0);",
        """    if(a.stud){
     // Rotate the whole drop about the skinned stud in world space. The spring
     // supplies only horizontal deflection from support motion, never head tilt.
     const f=skin(a.stud,0);
     origin.copy(a.stud.center).applyMatrix4(f);
     axis.set(0,-1,0);
     bob.step(origin,axis,dt);
     w.copy(axis).addScaledVector(bob.x,1/length).normalize();
     q.setFromUnitVectors(axis.transformDirection(f),w);
     continue;
    }
    origin.setScalar(0);axis.setScalar(0);""",
    )
    replace(
        "const hairTones151 =",
        """const ear152 = hair151 && new URLSearchParams(location.search).get('ear') !== 'c151';
const hairTones151 =""",
    )
    return player
