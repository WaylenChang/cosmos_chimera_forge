"""Unloaded fit. Preserve clip clocks, outfit slots and the original room."""
def revise(s, change):
    def replace(a,b):
        nonlocal s
        s=change(s,a,b)
    # The last four stations of the hood used a longer rear radius than the sides.
    replace('foot.z+Math.max(-.044,reach.z)*(1-Math.pow(1-t,1.75))+.007*t*t*t',
            'foot.z+(.033+.003*S(.84,1,u))*(-1+Math.pow(1-t,1.6))+.012*t*t*t')
    replace('foot.y+.084*t+.012*Math.sin(Math.PI*t)-.009*S(.89,1,u)*t',
            'foot.y+.081*t+.011*Math.sin(Math.PI*t)-.015*S(.86,1,u)*t')
    # Maintain a separate back ease at the return, including both braids.
    replace('    p.setXYZ(i*(cols+1)+j,v.x,v.y,v.z);\n    ids.push(chest', '''    const edge=S(.48,.98,t);
    const shoulder=S(.32,.45,angle)*(1-S(.57,.69,angle));
    v.y-=.004*edge*shoulder;
    v.z-=.005*edge*S(.26,.34,angle)*(1-S(.37,.47,angle));
    v.z+=.009*edge*S(.56,.74,angle)*(1-.3*S(.85,.93,angle));
    v.x*=1-.018*edge*shoulder;
    p.setXYZ(i*(cols+1)+j,v.x,v.y,v.z);
    ids.push(chest''')

    replace('const support=q.getZ(k)+side*(.005+.001*S(.05,.09,Math.abs(x)));',
            'const support=q.getZ(k)+side*(.005+.003*S(.05,.09,Math.abs(x)));')
    # The lining and outer jacket share a slot. Keep the shoulder allowance
    # outside the lining under forward arm reach without moving the neck seam.
    replace("  const coat=find('Kosode'),src=coat.geometry.attributes;", """  const coat=find('Kosode');
  reshape(coat,v=>{
   const side=S(.052,.095,Math.abs(v.x)),sleeve=S(1.21,1.265,v.y)*(1-S(1.32,1.382,v.y));
   const ease=side*sleeve;
   v.x*=1+.037*ease;
   v.z-=.010*ease*(1-S(-.065,-.015,v.z));
  });
  const src=coat.geometry.attributes;""")
    # Curve the facing from the standing collar back to its sewn edge.
    replace('g=grid(1,rows),ids=[],weights=[];', 'g=grid(2,rows),ids=[],weights=[];')
    replace('for(const [b,h,dst] of [[a,i,2*r],[src,k,2*r+1]]){',"""for(const [b,h,dst] of [[a,i,3*r],[a,i,3*r+1],[src,k,3*r+2]]){""")
    replace("     for(let c=0;c<4;c++){\n      ids.push(b.skinIndex", """     if(dst%3===1){
      const mid=new V().fromBufferAttribute(src.position,k).lerp(p,.52);
      mid.y-=.12*Math.sqrt(best);
      g.attributes.position.setXYZ(dst,mid.x,mid.y,mid.z);
     }
     for(let c=0;c<4;c++){
      ids.push(b.skinIndex""")
    replace("const src=coat.geometry.attributes;", """const src=coat.geometry.attributes;
  // Extend the existing back cap down over the lining during arm reach.
  for(const name of ['Shoulder','Shoulder.001']){
   reshape(find(name),v=>{
    const x=Math.abs(v.x);
    const arm=S(.084,.103,x)*(1-S(.155,.179,x));
    const w=arm*(1-S(1.304,1.364,v.y))*(1-S(-.045,-.015,v.z));
    v.y-=.041*w;
    v.z-=.024*w;
   });
  }""")

    replace("const support=q.getZ(k)+side*(.005+.003*S(.05,.09,Math.abs(x)));","const support=q.getZ(k)+side*(.005+.003*S(.05,.09,Math.abs(x))+(role==='yeh_chengxi'&&i<80?.004*S(.055,.079,Math.abs(x)):0));")
    replace('z-(.020+.006*smooth26(6,8,r))*w','z-(.020+.006*smooth26(6,8,r)+.006*smooth26(.065,.095,Math.abs(x)))*w')
    return s
