// 419 retains the integrated 416 grid. Condition the two connected walls
// together before applying the lining, without feeding display edits back.
#include "grid416.c"

#include "sweep419.h"
static V filtered[2*L];
static void diffuse419(void){
 for(int i=0;i<2*L;i++){
  int c=i%57,r=(i%L)/57;
  V a=q[i];
  if(c&&c<56)a=add(a,sub(lerp416(q[i-1],q[i+1],.5),q[i]),.58);
  if(r&&r<40){
   double t=height[i]/max(1e-8,height[i]+height[i+57]);
   a=add(a,sub(lerp416(q[i-57],q[i+57],t),q[i]),.32);
  }
  filtered[i]=a;
 }
 for(int i=0;i<2*L;i++)q[i]=filtered[i];
}
static void balance419(void){
 for(int c=0;c<57;c++){
  int end=L-57+c;
  double lengths[2]={0,0};
  for(int f=0;f<2;f++){
   for(int i=f*L+c+57;i<=end+f*L;i+=57)lengths[f]+=len(sub(q[i],q[i-57]));
  }
  double gain=(span[end]+span[end+L])/max(.001,lengths[0]+lengths[1])-1;
  V a=q[c],b=q[end],root=lerp416(a,b,.31);
  for(int f=0;f<2;f++){
   double correction=span[end+f*L]/max(.001,lengths[f])-1;
   for(int i=c+f*L;i<=end+f*L;i+=57){
    double t=span[i]/span[end+f*L];
    V d=sub(q[i],lerp416(a,b,t));
    q[i]=add(add(q[i],sub(q[i],root),gain),d,min(.072,max(-.072,1.55*(correction-gain))));
   }
  }
 }
}
static void contact419(void){
 seam416();
 for(int i=0;i<2*L;i++){
  arm(q+i,0,.013);
  arm(q+i,1,.013);
 }
}
void silk419(int init,double ax,double ay,double az){
 if(init)for(int i=0;i<2*L;i++){
  if(i%57)width[i]=len(sub(rest[i],rest[i-1]));
  if(i%L>=57){height[i]=len(sub(rest[i],rest[i-57]));span[i]=span[i-57]+height[i];}
 }
 seam416();
 sweep419((V){ax,ay,az});
 for(int pass=0;pass<5;pass++){
  diffuse419();
  if(pass<4)for(int row=0;row<2*L;row+=57)fill416(row,.56);
  for(int j=0;j<2*L;j++){
   int i=pass%2?2*L-j-1:j;
   if(i%L>=57)edge(q+i-57,q+i,height[i],1.18,i%L<114);
  }
  balance419();
  contact419();
 }
 for(int pass=0;pass<3;pass++){balance419();contact419();}
}

// As a waist pin crosses the pelvic axis it cannot define the panel's
// outward direction. Transport the radial direction of the cut in the
// pelvis frame and give the moving pin only a bounded steering influence.
static double previousLift[CAP];
static void lift419(int start,int n,int w,double gap,int init,double dt){
 double lift=-1;
 V anchor=read(skin[start+w/2].rest);
 V center=unit((V){anchor.x,0,anchor.z});
 for(int j=0;j<w;j++){
  V pin=q[j],cut=read(skin[start+j].rest);
  V local=unit((V){cut.x,0,cut.z});
  V radial=lerp416(center,local,.36);
  normal[j]=unit(add(radial,(V){pin.x,0,pin.z},1.8));
  lift=max(lift,support416(pin,normal[j],span[start+n-w+j],gap));
 }
 if(!init&&dt>=0&&dt<=.16){
  double prior=previousLift[start];
  if(prior>lift)lift+=(prior-lift)*(.045/(.045+dt));
 }
 previousLift[start]=lift;
 double horiz=sqrt(1-lift*lift),load=0;
 for(int i=w;i<n;i++){
  int j=i%w;
  V d=sub(q[i],q[j]);
  double deficiency=lift*dot(d,normal[j])-horiz*d.y;
  load=max(load,deficiency*ramp(span[start+i]/.08));
 }
 if(load<=0)return;
 double strength=ramp(load/.026);
 for(int j=0;j<w;j++){
  V pin=q[j],dir=add((V){0,lift,0},normal[j],horiz);
  for(int i=w+j;i<n;i+=w){
   V goal=add(pin,dir,span[start+i]);
   q[i]=lerp416(q[i],goal,strength);
  }
 }
}
#include "waist419.h"

// Preserve the moving two-wall derivative at the common crown and tip.
// Filter only unit directions. The original winding and gauge stay in force.
V *inward419(double sign0,double sign1){
 for(int f=0;f<2;f++){
  V *p=q+f*L,*other=q+(1-f)*L,*field=filtered+f*L;
  for(int i=0;i<L;i++){
   V du=sub(p[i+(i%57<56)],p[i-(i%57>0)]);
   V dv=i<57?sub(p[i+57],other[i+57]):i>=L-57?sub(other[i-57],p[i-57]):sub(p[i+57],p[i-57]);
   V d=cross(du,dv);
   if(dot(d,d)<=1e-20)__builtin_trap();
   field[i]=add((V){0},d,(f?sign1:sign0)/len(d));
  }
  for(int pass=0;pass<3;pass++){
   for(int i=57;i<L-57;i++){
    V v=add(add(add(field[i],field[i],1),field[i-57],1),field[i+57],1);
    if(i%57)v=add(v,field[i-1],1);
    if(i%57<56)v=add(v,field[i+1],1);
    normal[i]=dot(v,v)>1e-12?unit(v):field[i];
   }
   for(int i=57;i<L-57;i++)field[i]=normal[i];
  }
 }
 return filtered;
}
