  // Both limiting contact states can be infeasible in a sharply bent joint.
  // Warm start from the last supported surface, retaining current arm geometry.
  if(seed215&&stick.hits&&slide.hits){
   let best=stick;
   if(slide.hits<stick.hits&&slide.residual<=.000081){
    best=slide;copy185(stuck201,draw154);copy185(normal201,dirs172);
   }
   try{
    for(const [mix,slip] of [[1,0],[1,1],[.5,0],[.5,1]]){
     copy185(draw154,start201);
     for(let f=0;f<2;f++)for(let i=0;i<N;i++)draw154[f][i].lerp(prior215[f][i],mix);
     slip201=slip;
     route185();
     const trial=strain201(resolve196());
     if(trial.residual>.000081||trial.hits>best.hits)continue;
     if(trial.hits===best.hits&&trial.energy>=best.energy)continue;
     best=trial;copy185(stuck201,draw154);copy185(normal201,dirs172);
     if(!best.hits&&best.load<.04)break;
    }
   }finally{slip201=0}
   copy185(draw154,stuck201);copy185(dirs172,normal201);
   return best;
  }
