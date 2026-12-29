#include "drape426.h"
static void contact419(void);

// Reconstruct the open end in the current forearm frame. The supported
// cap and both free walls use a common material coordinate. No clip inputs.
static V elbow427(V p,V fore,V upper,V across,double bend){
 V along=rotate416(upper,across,.5*bend);
 V d=sub(p,joints[1]);
 double u=dot(d,fore),x=dot(d,cross(fore,across)),y=dot(d,across);
 V a;
 if(x>0){
  double phi=min(.5*bend,max(-.5*bend,u/max(.00001,x)));
  V axis=rotate416(along,across,phi);
  a=add(add(joints[1],axis,u-x*phi),cross(axis,across),x);
 }else{
  // The inner arc must clear both capsules before the free span leaves
  // the forearm. Fold the excess toward the bisector instead of averaging
  // points that may lie on opposite sides of the arm.
  double inset=min(.18,-x*sine(.5*bend)/max(.001,cosine(.5*bend)));
  double rem=u*(1-inset/.21);
  V l=add(add(joints[1],upper,rem-inset),cross(upper,across),x);
  V r=add(add(joints[1],fore,rem+inset),cross(fore,across),x);
  a=lerp416(l,r,smooth(-.012,.012,rem));
 }
 return add(a,across,y);
}
static void opening427(V across){
 V elbow=joints[1],upper=unit(sub(elbow,joints[0])),fore=unit(sub(joints[2],elbow));
 V outer=cross(fore,across);
 V crown=sub(joints[0],pins423[0]);
 V radial=unit(add(add((V){0},outer,dot(crown,cross(upper,across))),across,dot(crown,across)));
 if(dot(radial,radial)<.5)radial=outer;
 V tangent=cross(radial,fore);
 // The sewn sleeve resists roll about the forearm. Resolve the load
 // continuously even when gravity is parallel to the wrist.
 V gravity={0,-1,0};
 V load=unit(add(gravity,tip420,.42));
 double roll=1.35*dot(load,tangent);
 V down=add(add((V){0},radial,cosine(roll)),tangent,sine(roll));
 V side=cross(down,fore);
 double angleArm=dot(upper,fore);
 double bend=angle(len(cross(upper,fore)),angleArm);
 double slide=.013*smooth(.20,.82,-angleArm);
 // The coupled sheet carries an actual opening signal. Average a band,
 // retaining a compliant response around the loft of this cut.
 double stretch=0,cut=0;
 for(int r=26;r<36;r++)for(int c=42;c<57;c++){
  int i=r*57+c;
  stretch+=len(sub(q[i],q[i+L]));
  cut+=len(sub(rest[i],rest[i+L]));
 }
 double ease=.18*(stretch-cut)/max(.001,stretch+cut);
 for(int c=19;c<57;c++){
  int end=L-57+c;
  double blend=smooth(18,49,c);
  double length=.5*(span[end]+span[L+end]);
  double radius=.061;
  double cap=PI*.5*radius;
  V center=add(elbow,fore,(c-36)*.0046+.009+slide);
  V mid=center;
  double last=cap;
  V prev=guide[9*57+c];
  double previous=radius;
  for(int r=0;r<=40;r++){
   int i=r*57+c;
   double s=.5*(span[i]+span[L+i]);
   double half;
   if(s<=cap){
    mid=add(center,down,-radius*cosine(s/radius));
    half=radius*sine(s/radius);
   }else{
    // Integrate a continuous tangent from the cap into the swinging
    // tail. The half-width comes from the two original material stations.
    double dist=(s+last)*.5-cap;
    V moving=r>9?unit(sub(guide[i],prev)):load;
    double free=smooth(.0,.14,dist);
    V fall=unit(add(load,moving,.39*smooth(.04,.16,dist)));
    V direction=unit(lerp416(down,fall,free));
    double open=.5*len(sub(rest[i],rest[i+L]));
    double t=(s-cap)/max(.001,length-cap);
    double loft=radius*(1-t*t*t);
    half=(loft+(open-loft)*.68*smooth(0,.19,dist))*(1+ease*free);
    if(r==40)half=0;

    double h=s-last,d=half-previous;
    mid=add(mid,direction,sqrt(max(.04*h*h,h*h-d*d)));
    last=s;
   }
   previous=half;
   if(r>=9)prev=guide[i];
   for(int f=0;f<2;f++){
    int j=i+f*L;
    double sign=rest[f*L+20*57+c].z*rest[0].x>0?1:-1;
    V target=add(mid,side,sign*half);
    V wrapped=elbow427(target,fore,upper,across,bend);
    // Carry the supported interval only. Do not curl the free tip back
    // around a high forearm.
    double fall=smooth(.105,.275,s);
    target=lerp416(wrapped,target,fall);
    q[j]=lerp416(q[j],target,blend);
   }
  }
 }

 // Couple adjacent columns on both walls without changing the actual
 // mouth. Check the entire material bridge, not just the vertex.
 for(int pass=0;pass<3;pass++){
  for(int f=0;f<2;f++)for(int r=0;r<=40;r++){
   int start=f*L+r*57;
   for(int c=18;c<56;c++){
    int j=start+c;
    V avg=lerp416(q[j-1],q[j+1],.5);
    q[j]=lerp416(q[j],avg,.52);
    bridge425(q+j,q+j+1);
    if(r)bridge425(q+j-57,q+j);
   }
  }
  contact419();
 }

 // The outer arc costs fabric at a bent elbow. Only the free section
 // below the contact envelope can pay out or take up this length.
 // Use one displacement at the hem and allow local slip above it.
 V delta[57];
 for(int c=18;c<57;c++){
  double path=0;
  int end=L-57+c;
  for(int f=0;f<2;f++)for(int i=c+f*L+57;i<=end+f*L;i+=57)
   path+=.5*len(sub(q[i],q[i-57]));
  V tail=unit(sub(q[end],lerp416(q[end-12*57],q[end-12*57+L],.5)));
  double err=.5*(span[end]+span[end+L])-path;
  delta[c]=add((V){0},tail,min(.022,max(-.086,err))*smooth(18,40,c));
 }
 for(int c=19;c<57;c++){
  V shift={0};
  for(int h=-3;h<=3;h++)shift=add(shift,delta[c+h<18?18:c+h>56?56:c+h],(4-abs((double)h))/16.);
  for(int r=15;r<=40;r++){
   int i=r*57+c;
   double u=(r-15)/25.;
   double t=u*u*(2.-u);
   V mid=lerp416(q[i],q[i+L],.5);
   V drag=sub(guide[i],mid);
   drag.y=0;
   double gain=.21*smooth(18,46,c)*smooth(15,36,r);
   V d=add(add((V){0},shift,t),drag,gain*.15/sqrt(.0225+dot(drag,drag)));
   q[i]=add(q[i],d,1);
   q[i+L]=add(q[i+L],d,1);
  }
 }
}


// A central derivative can cancel at a return fold. Widen the stencil
// in the same yarn directions, continuing across the actual sewn rows.
// A collapsed neighbourhood still fails the original normal guard.
static V lining427(const V *p,const V *peer,int i){
 int c=i%57,r=i/57;
 for(int k=2;k<=4;k++){
  V left=p[i-(c<k?c:k)],right=p[i+(c+k>56?56-c:k)];
  V a=r<k?peer[(k-r)*57+c]:p[i-k*57];
  V b=r+k>40?peer[(80-r-k)*57+c]:p[i+k*57];
  V n=cross(sub(right,left),sub(b,a));
  if(dot(n,n)>1e-20)return n;
 }
 __builtin_trap();
}
