// Reuse 424's seam, arm broad phase and skirt exactly. Only the 425
// sleeve sweep and free section are reachable from the compiled entry.
#define sweep419 unusedSweep424
#include "drape424.h"
#undef sweep419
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
 // Measure torque in the sewn crown frame. The signed projection
 // remains continuous when the load crosses the opposite direction.
 V shoulder=sub(joints[0],pins423[0]);
 V outer=cross(upper,across);
 double crown=angle(dot(shoulder,across),dot(shoulder,outer));
 V radial=add(add((V){0},out,cosine(crown)),across,sine(crown));
 V tangent=cross(radial,axis);
 // A sewn crown resists torsion. Use the measured load for torque,
 // with no target angle in the elbow plane.
 double twist=-1.05*dot(unit(load),tangent);
 double phi=crown-twist;
 double slip=min(.79,max(-.58,.96*dot(unit(load),axis)));
 V side=cross(add(add((V){0},out,cosine(phi)),across,sine(phi)),axis);
 V want=unit(add(unit(load),(V){0,-1,0},.6));
 double k=3.2*dot(want,side);
 double station0=dot(sub(pins423[0],elbow),upper);
 for(int c=0;c<57;c++){
  double t=smooth(0,32,c);
  double u=(c-36)*.0046+(station0+.1656)*(1-t);
  double turn=crown-twist*t;
  V down=add(add((V){0},out,cosine(turn)),across,sine(turn));
  V side=cross(down,axis);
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
     double inset=min(.165,-x*sine(.5*bend)/max(.001,cosine(.5*bend)));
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

// Transport both faces together. Follow the freely integrated midline
// gradually below the support, retaining the existing inertial tip mode.
static void free425(void){
 free420();
 for(int c=1;c<57;c++){
  double weight=smooth(0,30,c);
  V top=lerp416(q[c],q[L+c],.5);
  V drift=sub(top,guide[L-57+c]);
  drift.y=0;
  for(int r=10;r<=40;r++){
   int i=r*57+c;
   V mid=lerp416(q[i],q[i+L],.5);
   double gain=.62*smooth(.10,.28,span[i])*weight;
   // Tilt the free tangent toward vertical while retaining local folds.
   V target=add(guide[i],drift,.88*span[i]/span[L-57+c]);
   V shift=sub(target,mid);
   q[i]=add(q[i],shift,gain);
   q[i+L]=add(q[i+L],shift,gain);
  }
 }
}

// A projected pair of nodes can still span an arm. Keep the material
// between distant neighbours on the outside of the same capsule.
static void bridge425(V *a,V *b){
 V d=sub(*b,*a);
 if(dot(d,d)<.025*.025)return;
 V p=add(*a,d,.5),m=p;
 if(nearArm424(m,0))arm(&m,0,.013);
 if(nearArm424(m,1))arm(&m,1,.013);
 V lift=sub(m,p);
 double depth=len(lift);
 if(depth<1e-7)return;
 // Correct across the edge. Sliding along it leaves the crossing intact.
 lift=add(lift,d,-dot(lift,d)/dot(d,d));
 lift=add((V){0},unit(lift),min(.026,depth));
 *a=add(*a,lift,1);*b=add(*b,lift,1);
}
static void resolve425(void){
 for(int f=0;f<2;f++)for(int r=1;r<=40;r++){
  int row=f*L+r*57;
  for(int c=1;c<57;c++){
   V *p=q+row+c;
   bridge425(p-57,p);
   bridge425(p-1,p);
   if(c<56){
    V u=sub(lerp416(*(p-1),*(p+1),.5),*p);
    if(dot(u,u)>.000016)*p=add(*p,u,.63);
   }
  }
  strip(row,0,57,1.24,.38);
 }
}
