#include "soft423.h"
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
 double twist=-1.13*dot(unit(load),tangent)-.72*dot(out,tangent);
 // At deep flexion the two capsules converge. Route the crown
 // through the inside of the bend so that both walls reach the outer
 // arc without switching to opposite sides of the support.
 double closed=smooth(1.24,1.94,bend);
 double target=crown-twist;
 double turnToElbow=angle(sine(target),cosine(target));
 twist+=closed*(turnToElbow-.38*dot(unit(load),across));
 double phi=crown-twist;
 double slip=min(.79,max(-.58,.96*dot(unit(load),axis)));
 V side=cross(add(add((V){0},out,cosine(phi)),across,sine(phi)),axis);
 V want=unit(add(unit(load),(V){0,-1,0},.6));
 double k=5.2*dot(want,side);
 double station0=dot(sub(pins423[0],elbow),upper);
 for(int c=0;c<57;c++){
  double t=smooth(0,32-8*closed,c);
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



// Carry the displacement of the last sewn point down the return.
// Targeting the same position on successive free rows collapses their area.
static void attach424(void){
 for(int f=0;f<2;f++){
  V delta={0};
  for(int r=0;r<33;r++){
   int i=f*L+57*r;
   if(r<=15)delta=sub(stitch423(f,r),q[i]);
   double strength=1-smooth(15,33,r);
   for(int c=0;c<26;c++)
    q[i+c]=add(q[i+c],delta,strength*(1-smooth(0,26,c)));
  }
 }
}

static void free424(void){
 free420();
 V upper=unit(sub(joints[1],joints[0]));
 V fore=unit(sub(joints[2],joints[1]));
 V vertical={0,-1,0};
 // When the forearm crosses the chest the opening hangs from the bent
 // elbow. Transport the material over the elbow in an arc before it
 // returns towards gravity. Keep the seam and both walls together.
 V outward=unit((V){upper.x,0,upper.z});
 V hinge=cross(vertical,outward);
 double fold=smooth(.18,.92,1-dot(upper,fore))*smooth(.02,.22,1-upper.y*upper.y);
 for(int c=17;c<57;c++){
  double weight=smooth(17,48,c);
  for(int r=11;r<=40;r++){
   int i=r*57+c;
   V mid=lerp416(q[i],q[i+L],.5);
   V shift=sub(guide[i],mid);
   double gain=.54*smooth(.12,.36,span[i])*weight;
   V d=sub(add(mid,shift,gain),joints[1]);
   double h=dot(d,vertical);
   double tilt=(.153-dot(d,outward))/max(.08,h);
   double turn=fold*weight*smooth(0,.12,h)*min(.57,max(0,tilt));
   V correction=add(add((V){0},d,cosine(turn)-1),cross(hinge,d),sine(turn));
   correction=add(correction,hinge,dot(hinge,d)*(1-cosine(turn)));
   shift=add(correction,shift,gain);
   q[i]=add(q[i],shift,1);
   q[i+L]=add(q[i+L],shift,1);
  }
 }
}
// A pleat already clear of the support can carry the simulated motion
// in both radial and tangential directions.
static V pleat424(V p,V goal,V radial,double pressure,double s,double load,double lift){
 double release=smooth(.03,.21,s)*(1-smooth(-.88,-.50,lift));
 V support=pleat420(p,goal,radial,pressure,s,load,lift);
 V loose=lerp416(support,p,release*(1-load));
 // Preserve the lateral component of the simulated pleat even when
 // its lift is constrained. Limit sliding at supported edges.
 V tangent={radial.z,0,-radial.x};
 double shear=dot(sub(p,goal),tangent);
 double free=release*(1-.80*load);
 return add(loose,tangent,free*min(.033,max(-.033,shear))*.86);
}


// Each segment remains fixed for the duration of the contact iterations.
// The bounds strictly enclose the tapered support including the 13 mm pad.
static V lo424[2],hi424[2];
static void bounds424(void){
 for(int k=0;k<2;k++){
  double pad=k?.055:.074;
  V a=joints[k],b=joints[k+1];
  lo424[k]=(V){min(a.x,b.x)-pad,min(a.y,b.y)-pad,min(a.z,b.z)-pad};
  hi424[k]=(V){max(a.x,b.x)+pad,max(a.y,b.y)+pad,max(a.z,b.z)+pad};
 }
}
static int nearArm424(V p,int k){
 V a=lo424[k],b=hi424[k];
 return p.y>=a.y && p.y<=b.y && p.x>=a.x && p.x<=b.x && p.z>=a.z && p.z<=b.z;
}
