   // On the unit sphere each incident gap and signed inner area is
   // affine in this director. Search the closest point on each guard
   // circle and its intersections with other guards, including the cap.
   function improve263(){
    let count=0;
    function plane(axis,value){
     const size=axis.length();
     if(size<1e-12||Math.abs(value)>size)return;
     const q=guards263[count++];
     q.axis.copy(axis).divideScalar(size);q.level=value/size;
    }
    plane(original[first][i],bound+1e-8);
    for(let k=0;k<hi;k++){
     const s=star[k];
     const g=s.normal.dot(x)-s.gap,h=s.slope.dot(x)-s.area;
     plane(s.normal,g+floor(s.gap,.5)+1e-7);
     plane(s.slope,h+floor(s.area,0)+1e-7);
     if(s.gap<.5)plane(s.normal,g+.501);
     if(s.gap<0)plane(s.normal,g+.001);
     if(s.area<0)plane(s.slope,h+.001);
    }
    for(let j=0;j<count;j++){
     const {axis:u,level:l}=guards263[j];
     a.copy(x).addScaledVector(u,-x.dot(u));
     if(a.lengthSq()>1e-16){
      v.copy(a).setLength(Math.sqrt(Math.max(0,1-l*l))).addScaledVector(u,l).normalize();
      evaluate263();
     }
     for(let k=0;k<j;k++){
      const {axis:d,level:t}=guards263[k];
      const cos=u.dot(d),det=1-cos*cos;
      if(det<1e-10)continue;
      a.copy(u).multiplyScalar((l-cos*t)/det).addScaledVector(d,(t-cos*l)/det);
      const r=1-a.lengthSq();
      if(r<0)continue;
      b.crossVectors(u,d).multiplyScalar(Math.sqrt(r/det));
      v.addVectors(a,b).normalize();evaluate263();
      v.subVectors(a,b).normalize();evaluate263();
     }
    }
   }
