// Skinned landmarks travel in the unused second row before sweep.
static V pins423[32];
static void readPins423(void){
 for(int i=0;i<32;i++)pins423[i]=q[57+i];
}
static V stitch423(int f,int r){
 return pins423[16*f+(r<15?r:15)];
}
static void pin423(void){
 for(int f=0;f<2;f++)for(int r=0;r<=15;r++)
  q[f*L+r*57]=stitch423(f,r);
}
static void relaxPins423(void){
 for(int f=0;f<2;f++)for(int r=0;r<=40;r++){
  int i=f*L+57*r;
  V delta=sub(stitch423(f,r),q[i]);
  for(int c=0;c<26;c++)q[i+c]=add(q[i+c],delta,(1-smooth(0,20,c))*(1-smooth(15,40,r)));
 }
}
// Use a common direction for the free fall. Extend only the central
// supported arc around the hinge. A long tangent must not sweep out a
// second elbow at the hanging tip.
static void sweep419(V across){
 V elbow=joints[1],upper=unit(sub(elbow,joints[0])),fore=unit(sub(joints[2],elbow));
 double bend=angle(len(cross(upper,fore)),dot(upper,fore));
 V axis=rotate416(upper,across,bend*.5),out=cross(axis,across);
 V load={0};
 for(int c=24;c<57;c++){
  V root=add(elbow,c<36?upper:fore,(c-36)*.0046);
  load=add(load,sub(q[L-57+c],root),1./33);
 }
 // The shoulder crown sets the orientation. The elbow plane only
 // defines the obstacle. Transfer limited torque from the free fabric.
 V front=unit(sub(pins423[15],pins423[31]));
 double winding=rest[20*57].z*rest[0].x>0?1:-1;
 V ref=unit(add((V){0},cross(upper,front),winding));
 ref=unit(add(ref,add(front,upper,-dot(front,upper)),-2.7));
 ref=rotate416(ref,across,.5*bend);
 V lateral=cross(ref,axis);
 double phi=.31*dot(unit(load),lateral);
 double slip=min(.84,max(-.65,.97*dot(unit(load),axis)));
 V down=add(add((V){0},ref,cosine(phi)),lateral,sine(phi));
 V side=cross(down,axis);
 // A cylindrical bend about the width direction preserves the length of
 // the free material. Turn both walls, including the binding, together.
 V want=unit(add(unit(load),(V){0,-1,0},.6));
 double k=min(5.2,max(-5.2,4.0*angle(dot(want,side),dot(want,down))));
 for(int c=0;c<57;c++){
  double u=(c-36)*.0046;
  double radius=.058+.016*(1-smooth(0,20,c));
  double target=.5*(span[L-57+c]+span[2*L-57+c]);
  double z=(target-PI*radius)*slip;
  double lo=0,hi=1.53;
  for(int i=0;i<15;i++){
   double a=.5*(lo+hi),t=radius*sine(a)/cosine(a);
   if(radius*(PI-a)+sqrt(t*t+z*z)<target)lo=a;else hi=a;
  }
  double arc=radius*(PI-lo);
  V tip=add(add((V){0},down,radius/cosine(lo)),axis,z);
  for(int f=0;f<2;f++){
   int start=f*L+c;
   double sign=rest[start+20*57].z*rest[0].x>0?1:-1;
   for(int i=start;i<=start+L-57;i+=57){
    double s=span[i]*target/span[start+L-57],a=min(arc,s)/radius;
    V d=add(add((V){0},down,-radius*cosine(a)),side,sign*radius*sine(a));
    if(s>arc)d=lerp416(d,tip,(s-arc)/(target-arc));
    // Common rounded bend, shorter on the inside, longer on the outside.
    double x=dot(d,out),y=dot(d,across);
    double station=u+dot(d,axis);
    V p;
    if(x>.0001){
     double turn=max(-.5*bend,min(.5*bend,station/x));
     V dir=rotate416(axis,across,turn);
     p=add(add(elbow,dir,station-x*turn),cross(dir,across),x);
    }else{
     double inset=min(.125,-x*sine(.5*bend)/max(.001,cosine(.5*bend)));
     double along=station*(1-inset/.225);
     V a=add(add(elbow,upper,along-inset),cross(upper,across),x);
     V b=add(add(elbow,fore,along+inset),cross(fore,across),x);
     p=lerp416(a,b,smooth(-.012,.012,along));
    }
    p=add(p,across,y);
    V rel=sub(p,elbow);
    double u0=dot(rel,down)-.085,v0=dot(rel,side);
    if(u0>0&&abs(k)>.001){
     double a=u0*k;
     p=add(p,down,(1/k-v0)*sine(a)-u0);
     p=add(p,side,(1/k-v0)*(1-cosine(a)));
    }
    q[i]=p;
   }
  }
 }
}
