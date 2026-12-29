  // Integrate the missing length along each edge direction. Moving the
  // endpoints alone leaves the middle of a uniformly shortened seam stuck.
  // Remove the mean translation before applying the shared yarn constraints.
  if(rebound>0){
   V shift[W]={{0}},mean={0};
   double err=0,shortfall=0;
   for(int c=1;c<W;c++){
    V edge=sub(hem[c],hem[c-1]);
    double len=length(edge),missing=seam189(c)-len;
    err+=missing;
    shift[c]=shift[c-1];
    if(missing>0&&len>1e-10){
     shortfall+=missing;
     shift[c]=add(shift[c],scale(edge,missing/len));
    }
    mean=add(mean,shift[c]);
   }
   double rate=clamp(err/(shortfall+1e-12),0,1)*2.5*rebound;
   for(int c=0;c<W;c++){
    V relief=sub(shift[c],scale(mean,1.0/W));
    delta[c]=add(delta[c],scale(relief,rate));
   }
  }
