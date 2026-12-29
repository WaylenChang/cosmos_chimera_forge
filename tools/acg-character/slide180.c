 // Backtrack along the same spheroid when a triangle or arm blocks a full slide.
 for(int probe=0;probe<4;probe++,step*=.4){
  double c=clamp(old+2*step/sum,-.999999999,.999999999);
  V radial=sub(x,a);
  radial=sub(radial,scale(axis,dot(radial,axis)));
  double radius=.5*__builtin_sqrt((sum>d?sum-d:0)*(sum+d)*(1-c*c));
  if(dot(radial,radial)<1e-22&&radius>1e-9)return;
  V next=add(add(a,scale(axis,.5*(d+sum*c))),scale(normalized(radial),radius));
  int ok=1;
  for(int j=start;j<end;j++)if(!safe179(next,s.normal[j-start],ring[j],ring[j+1])){ok=0;break;}
  if(!ok)continue;
  if(length(sub(clear(next,i),next))<1e-9){p[i]=next;return;}
  // A long chord may already run between two overlapping arm proxies.
  // Stay within 0.1 mm of it and never increase its clearance correction.
  V e=sub(step>0?b:a,x);
  if(length(e)<=5*(step>0?pitch[i+W]:pitch[i]))continue;
  double t=clamp(dot(sub(next,x),e)/(dot(e,e)+1e-18),0,1);
  V on=add(x,scale(e,t));
  if(length(sub(next,on))<.0001&&
     length(sub(clear(next,i),next))<=length(sub(clear(on,i),on))){
   p[i]=next;return;
  }
 }
