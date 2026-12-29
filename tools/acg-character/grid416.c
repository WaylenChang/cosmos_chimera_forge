// Private per-worker memory layout, transforms and material metrics from 415.
#include "grid415.c"

// The wrapped surface arrives with both material paths on the correct side.
// Keep the seams common during each relaxation, including the final contact.
static void seam416(void){
 for(int j=0;j<114;j++){
  int i=j<57?j:L-114+j;
  q[i]=q[i+L]=add(q[i],sub(q[i+L],q[i]),.5);
 }
}
// Solve the circular contact and free tangent of each section, as in
// wrap161. The seam load comes from the current integrated cloth, with
// axial slip around the inside bend. The two walls share a common tip.
#define PI 3.141592653589793
static double smooth(double a,double b,double x){return ramp((x-a)/(b-a));}
static double sine(double x){
 // All rotations use the short arc.
 if(x>PI/2)x=PI-x;
 if(x<-PI/2)x=-PI-x;
 double y=x*x;
 return x*(1+y*(-1./6+y*(1./120+y*(-1./5040+y*(1./362880+y*(-1./39916800+y/6227020800.))))));
}
static double cosine(double x){return sine(PI/2-abs(x));}
static V rotate416(V x,V axis,double a){return add(add((V){0},x,cosine(a)),cross(axis,x),sine(a));}
static V lerp416(V a,V b,double t){return add(a,sub(b,a),t);}
static void wrap416(V across){
 V elbow=joints[1],upper=sub(elbow,joints[0]),fore=sub(joints[2],elbow);
 double length=len(upper),radiusFore=len(fore);
 upper=unit(upper);fore=unit(fore);
 V first=cross(across,upper),second=cross(across,fore);
 double bend=angle(len(cross(upper,fore)),dot(upper,fore));
 double half=sine(bend*.5)/max(.0001,cosine(bend*.5));
 for(int c=0;c<57;c++){
  double station=max(.006-length,(c-36)*.0046);
  V root=add(elbow,station<0?upper:fore,station);
  normal[c]=sub(q[L-57+c],root);
 }
 double common=dot(normal[56],across),previous=0;
 for(int c=0;c<57;c++){
  int end=L-57+c;
  double station=max(.006-length,(c-36)*.0046);
  V axis=rotate416(upper,across,smooth(26,46,c)*bend);
  V root=add(elbow,station<0?upper:fore,station);
  double radius=.051+.014*(1-smooth(0,.55,(station+length)/length));
  double target=.5*(span[end]+span[L+end]);
  V load={0};
  double total=0;
  for(int j=0;j<57;j++){
   double w=(1+3.*j/57)/(1+.01*(c-j)*(c-j));
   load=add(load,normal[j],w);total+=w;
  }
  load=add((V){0},load,1/total);
  double axial=dot(load,axis);
  V down=add(load,axis,-axial),tangent=cross(axis,across);
  double z=(target-radius*PI)*axial/max(.001,len(load));
  double phi=angle(dot(down,across)+.24*common/max(.01,len(down)),dot(down,tangent));
  if(c)phi+=2*PI*__builtin_nearbyint((previous-phi)/(2*PI));
  previous=phi;
  phi+=(min(1.22,max(-1.22,phi))-phi)*smooth(.26,1.6,bend);
  if(phi>PI)phi-=2*PI;else if(phi<-PI)phi+=2*PI;
  down=add(add((V){0},tangent,cosine(phi)),across,sine(phi));
  V side=cross(down,axis);
  double low=0,high=1.53;
  for(int k=0;k<14;k++){
   double a=.5*(low+high),h=radius*sine(a)/cosine(a);
   if(radius*(PI-a)+sqrt(h*h+z*z)<target)low=a;else high=a;
  }
  double sweep=PI-low,arc=sweep*radius;
  V tip=add(add(root,down,radius/cosine(low)),axis,z);
  for(int f=0;f<2;f++){
   int start=f*L+c;
   double sign=rest[start+20*57].z*rest[0].x>0?1:-1;
   for(int i=start;i<=end+f*L;i+=57){
    double s=span[i]*target/span[end+f*L];
    double theta=min(sweep,s/radius);
    V p=add(add(root,down,-radius*cosine(theta)),side,sign*radius*sine(theta));
    if(s>arc)p=lerp416(p,tip,(s-arc)/(target-arc));
    V delta=sub(p,root);
    double inside=-dot(delta,tangent),u=station+dot(delta,axis);
    if(inside<-.0001){
     double rho=-inside,offset=u+rho*bend*.5;
     double turn=min(bend,max(0,offset/rho));
     V dir=rotate416(upper,across,turn);
     V outer=add(add(add(elbow,dir,offset-rho*turn),cross(dir,across),rho),across,dot(delta,across));
     p=lerp416(p,outer,(1-smooth(.06,.13,rho))*smooth(.003,.028,rho));
    }else if(inside>0){
     double inset=min(.70*length,inside*half);
     double pos=u*(1-min(.95,inset/(u<0?length:radiusFore))*(1-smooth(.03,.09,inside)));
     V a=add(add(elbow,upper,pos-inset),first,inside);
     V b=add(add(elbow,fore,pos+inset),second,inside);
     V inner=add(lerp416(a,b,smooth(-.0023,.0023,pos)),across,dot(delta,across));
     p=lerp416(p,inner,(1-smooth(.055,.195,abs(u)))*(1-smooth(.055,.095,inside)));
    }
    double release=smooth(.03,.185+(2*PI*radius-.185)*(1-smooth(.4,1,bend)+smooth(1.75,2.14,bend)),s-arc)*smooth(.215,.315,target);
    q[i]=lerp416(p,q[i],release);
   }
  }
 }
}

// Restore horizontal path length through the whole strip. Keep most of the
// correction on the free side of the supported upper-arm station.
static void fill416(int row,double recovery){
 V sum={0},d={0};
 for(int j=1;j<57;j++){
  int i=row+j;
  V a=sub(q[i],q[i-1]);
  double l=max(1e-10,len(a)),scale=width[i]/l-1;
  d=add(d,a,scale<0?scale:recovery*min(1.2,scale));
  copy[j]=d;
  sum=add(sum,d,1);
 }
 sum=lerp416(add((V){0},sum,1./57),copy[12],.92);
 for(int j=0;j<57;j++)q[row+j]=add(q[row+j],sub(copy[j],sum),.97);
}
void silk416(int init,double ax,double ay,double az){
 if(init)for(int i=0;i<2*L;i++){
  if(i%57)width[i]=len(sub(rest[i],rest[i-1]));
  if(i%L>=57){height[i]=len(sub(rest[i],rest[i-57]));span[i]=span[i-57]+height[i];}
 }
 seam416();
 wrap416((V){ax,ay,az});
 for(int pass=0;pass<3;pass++){
  for(int row=0;row<2*L;row+=57)fill416(row,.64);
  for(int j=0;j<2*L;j++){
   int i=pass==1?2*L-j-1:j;
   if(i%L>=57)edge(q+i-57,q+i,height[i],1.32,i%L<114);
  }
  // Recover path length over the free strip without moving its support.
  if(pass==1)for(int f=0;f<2;f++)for(int c=0;c<57;c++){
   int first=f*L+c,last=first+L-57;
   double current=0;
   for(int i=first+57;i<=last;i+=57)current+=len(sub(q[i],q[i-57]));
   double diff=span[last]-current;
   int pivot=first+8*57;
   double gain=min(.38,max(-.22,diff/max(.06,current-span[pivot])))*smooth(0,16,c);
   for(int i=pivot+57;i<=last;i+=57)q[i]=add(q[i],sub(q[i],q[pivot]),gain);
  }
  seam416();
  for(int i=0;i<2*L;i++){
   arm(q+i,0,.010);
   arm(q+i,1,.010);
  }
 }
}

// Minimum vertical component of a unit yarn from its moving pin. Intersect
// the pattern meridian with the tapered thigh, then take the upper tangent.
// A short cut can end on the near side before reaching the tangent point.
static double support416(V pin,V out,double cut,double gap){
 double lift=-1;
 for(int k=0;k<4;k+=2){
  V axis=sub(legs[k+1],legs[k]);
  for(int b=0;b<=12;b++){
   double t=b/12.;
   V d=sub(add(legs[k],axis,t),pin);
   double a=dot(d,out),lateral=d.x*out.z-d.z*out.x;
   double rad=.116-.056*t+min(.025,gap);
   double sigma=rad*rad-lateral*lateral;
   if(sigma<=0||a<-.090)continue;
   double ll=a*a+d.y*d.y;
   if(ll<1e-7||ll>(cut+rad)*(cut+rad))continue;
   double h=sqrt(max(0,ll-sigma)),z=sqrt(sigma);
   if(h>cut){
    double along=(ll+cut*cut-sigma)/(2*cut);
    z=sqrt(max(0,ll-along*along));h=along;
   }
   double rise=(d.y*h+a*z)/ll;
   if(a*h<d.y*z)rise=d.y>0?1:-1;
   double active=ramp(sigma/.0012)*ramp((a+.090)/.045);
   lift=max(lift,min(.92,active*(1+rise)-1));
  }
 }
 return lift;
}

// Integrate local directions rather than shortening the whole hem under
// load. A common lower bound for the panel keeps its folded edges together.
static void lift416(int start,int n,int w,double gap){
 double lift=-1;
 V center=unit((V){q[w/2].x,0,q[w/2].z});
 for(int j=0;j<w;j++){
  V pin=q[j];
  normal[j]=unit(lerp416(center,unit((V){pin.x,0,pin.z}),.36));
  lift=max(lift,support416(pin,normal[j],span[start+n-w+j],gap));
 }
 double horiz=sqrt(1-lift*lift),load=0;
 // Signed distance to the tangent catches a compressed path even when its
 // hem is higher than the fully extended endpoint.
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
   double l=span[start+i];
   V goal=add(pin,dir,l);
   q[i]=lerp416(q[i],goal,strength);
  }
 }
}

void waist416(int start,int n,int w,double gap,int init){
 if(n<=0||n>L||start<0||start>CAP-2*n||w<2||w>57||n%w||n<w*2)__builtin_trap();
 if(init){
  for(int i=0;i<2*n;i++)rest[i]=read(skin[start+i].rest);
  for(int i=0;i<n;i++){
   int k=start+i;
   if(i%w)width[k]=len(sub(rest[i],rest[i-1]));
   if(i>=w){height[k]=len(sub(rest[i],rest[i-w]));span[k]=span[k-w]+height[k];}
   V delta=sub(rest[i+n],rest[i]);
   gauge[k]=len(delta);
   winding[k]=dot(direction(rest,i,n,w),delta)<0?-1:1;
  }
 }
 for(int i=0;i<n;i++){
  q[i]=transform(start+i,i);
  transform(start+n+i,n+i);
 }
 for(int i=w;i<n;i++)contact(i,start+i,w,gap);
 lift416(start,n,w,gap);
 for(int pass=0;pass<2;pass++){
  for(int row=w;row<n;row+=w)strip(row,start,w,gap<.02?1.16:1,1);
  if(!pass)warp(start,n,w,.84);
  else for(int j=0;j<w;j++){
   V prev=q[j],move={0};
   for(int i=w+j;i<n;i+=w){
    V d=sub(q[i],prev);
    prev=q[i];
    move=add(move,d,height[start+i]/max(1e-9,len(d))-1);
    q[i]=add(q[i],move,.90);
   }
  }
 }
 for(int row=w;row<n;row+=w)strip(row,start,w,gap<.02?1.20:1,1);
 for(int i=0;i<n;i++){
  normal[i]=direction(q,i,n,w);
  if(gap<.02){
   double v=(q[i].y-.56)*100;
   if(v<0||v>=51)continue;
   double r=sqrt(q[i].x*q[i].x+q[i].z*q[i].z);
   int j=(int)(80.5+angle(q[i].x,q[i].z)*12.73239544735+40)%80;
   int b=(int)(v+.5);
   for(int t=b?b-1:0;t<=min(51,b+1);t++)for(int z=-1;z<=1;z++){
    int at=t*80+(j+z+80)%80;
    liner[at]=max(liner[at],r-.003*(z*z+(t-v)*(t-v)));
   }
  }
 }
 for(int i=0;i<n;i++){
  V d=add((V){0},normal[i],3);
  if(i%w)d=add(d,normal[i-1],1);
  if(i%w<w-1)d=add(d,normal[i+1],1);
  if(i>=w)d=add(d,normal[i-w],1);
  if(i<n-w)d=add(d,normal[i+w],1);
  commit(start+i,i,q[i]);
  commit(start+n+i,n+i,add(q[i],unit(d),gauge[start+i]*winding[start+i]));
 }
}
