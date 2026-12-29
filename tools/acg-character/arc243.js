    if(finished===2){
     // Minimize neighbouring edge energy along the feasible circular arc.
     const cost=()=>{
      let energy=0;
      for(let f=0;f<2;f++)for(let i=c;i<base;i+=w){
       const a=grid[f],b=cut[f],weight=i<w?1:.35;
       for(const j of [i-1,i+1]){
        const error=a[i].distanceTo(a[j])-b[i].distanceTo(b[j]);
        energy+=weight*error*error;
       }
      }
      return energy;
     };
     const prior=score(c,true);
     let minimum=cost(),best=0;
     const span=it<2?.08:it<4?.035:.015;
     for(const step of [-span,span]){
      const move=Math.max(-limit,Math.min(limit,angle[c]+step))-angle[c];
      if(Math.abs(move)<1e-8)continue;
      rotate(c,move);
      const value=cost()+.02*(move*radius[c])**2;
      if(value<minimum&&score(c)<=prior+1e-10){minimum=value;best=move}
      rotate(c,-move);
     }
     if(best){rotate(c,best);angle[c]+=best}
     continue;
    }
