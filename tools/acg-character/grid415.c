// Compact post-skin textile constraints. The moving grid, contact envelope and
// both faces belong to one garment worker. Distances are in metres.
#define sqrt __builtin_sqrt
#define min __builtin_wasm_min_f64
#define max __builtin_wasm_max_f64
#define abs __builtin_fabs
typedef struct {double x,y,z;} V;
typedef struct {float x,y,z;} P;
typedef struct {V x,y,z,t;} Frame;
typedef struct {V a,b,c;double d;} Inverse;
typedef struct {int id[4];float w[4];P rest;} Skin;
enum { L=2337, CAP=42000, B=512 };
static V sub(V a,V b){return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static V add(V a,V b,double s){return (V){a.x+b.x*s,a.y+b.y*s,a.z+b.z*s};}
static double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static double len(V a){return sqrt(dot(a,a));}
static V cross(V a,V b){return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static V unit(V a){return add((V){0},a,1/max(1e-10,len(a)));}
static double ramp(double x){x=min(1,max(0,x));return x*x*(3-2*x);}
static V read(P v){return (V){v.x,v.y,v.z};}
static P write(V v){return (P){v.x,v.y,v.z};}
static V legs[4],q[2*L],copy[57],joints[3],rest[2*L],normal[L];
static P points[CAP];
static Skin skin[CAP];
static double matrices[16*B],width[CAP],height[CAP],span[CAP],gauge[CAP],winding[CAP];
static float field[4160],liner[4160];
static V original[2*L];
static Inverse inverse[2*L];
__attribute__((import_module("env"),import_name("angle"))) double angle(double,double);
void *ptr415(int id){
 switch(id){
 case 0:return points;
 case 1:return skin;
 case 2:return matrices;
 case 3:return field;
 case 4:return liner;
 case 5:return q;
 case 6:return rest;
 case 7:return joints;
 case 8:return legs;
 default:__builtin_trap();
 }
}
static void edge(V *a,V *b,double target,double gain,int fixed){
 V delta=sub(*b,*a);
 double dd=dot(delta,delta);
 if(dd<1e-14)return;
 double factor=1-target/sqrt(dd);
 if(factor<0)factor*=.22;
 factor*=gain;
 if(!fixed){factor*=.5;*a=add(*a,delta,factor);}
 *b=add(*b,delta,-factor);
}
static void arm(V *x,int k,double pad){
 V d=sub(joints[k+1],joints[k]),p=sub(*x,joints[k]);
 double t=min(1,max(0,dot(p,d)/max(1e-9,dot(d,d))));
 V diff=add(p,d,-t);
 double r=pad+(k?.041-.012*t+.004*t*t:.044+.016*(1-ramp(t/.48))-.003*t+.002*t*t);
 double l2=dot(diff,diff);
 if(l2<r*r)*x=add(*x,diff,r/sqrt(max(1e-12,l2))-1);
}
// Integrate the corrected edge vectors and recentre the strip as in 414
// limit313. This propagates tension over the full width in one traversal.
static void strip(int row,int offset,int w,double give,double gain){
 V sum={0},d={0};
 for(int j=1;j<w;j++){
  int i=row+j;
  V a=sub(q[i],q[i-1]);
  double l2=dot(a,a),maxLength=give*width[offset+i];
  if(l2>maxLength*maxLength)d=add(d,a,maxLength/sqrt(l2)-1);
  copy[j]=d;
  sum=add(sum,d,1);
 }
 sum=add((V){0},sum,1./w);
 for(int j=0;j<w;j++)q[row+j]=add(q[row+j],sub(copy[j],sum),gain);
}
static void warp(int start,int n,int w,double weight){
 for(int i=w;i<n;i++){
  V d=sub(q[i],q[i-w]);
  double l=len(d);
  if(l<1e-10)continue;
  double s=height[start+i]/l-1;
  q[i]=add(q[i],d,s*weight*(s>0?.55:1));
 }
}
void silk415(int init){
 if(init)for(int i=0;i<2*L;i++){
  if(i%57)width[i]=len(sub(rest[i],rest[i-1]));
  if(i%L>=57)height[i]=len(sub(rest[i],rest[i-57]));
 }
 // Distribute slack between the two sewn faces, including the turned hem.
 for(int pass=0;pass<3;pass++){
  for(int row=0;row<2*L;row+=57)strip(row,0,57,1.025,pass==2?.64:.38);
  for(int j=0;j<2*L;j++){
   int i=pass%2?2*L-j-1:j;

   if(i%L>=57)edge(q+i-57,q+i,height[i],1.21,i%L<114);
  }
  for(int i=0;i<2*L;i++){
   if(pass==2){arm(&q[i],0,.014);arm(&q[i],1,.014);}
   if(i<L&&(i<57||i>=L-57)){
    V mid=add(q[i],sub(q[i+L],q[i]),.5);
    q[i]=q[i+L]=mid;
   }
  }
 }
 // Dissipate cross-strip tension after contact within the clearance budget.
 for(int row=0;row<2*L;row+=57){
  for(int j=0;j<57;j++)rest[j]=q[row+j];
  strip(row,0,57,1.01,.91);
  for(int j=0;j<57;j++){
   V d=sub(q[row+j],rest[j]);
   if(dot(d,d)>.000081)q[row+j]=add(rest[j],d,.009/len(d));
  }
 }
}
static V transform(int index,int i){
 Skin *s=skin+index;
 Frame m={0};
 for(int k=0;k<4;k++){
  double w=s->w[k];if(w==0)continue;
  if((unsigned)s->id[k]>=B)__builtin_trap();
  const double *a=matrices+16*s->id[k];
  m.x=add(m.x,(V){a[0],a[1],a[2]},w);
  m.y=add(m.y,(V){a[4],a[5],a[6]},w);
  m.z=add(m.z,(V){a[8],a[9],a[10]},w);
  m.t=add(m.t,(V){a[12],a[13],a[14]},w);
 }
 V a=cross(m.y,m.z),b=cross(m.z,m.x),c=cross(m.x,m.y);
 double det=dot(a,m.x);
 if(abs(det)<1e-7)__builtin_trap();
 inverse[i]=(Inverse){a,b,c,1/det};
 P p=points[index];
 return original[i]=add(add(add(m.t,m.x,p.x),m.y,p.y),m.z,p.z);
}
static void commit(int index,int i,V target){
 V d=sub(target,original[i]);
 Inverse a=inverse[i];
 V delta={dot(a.a,d),dot(a.b,d),dot(a.c,d)};
 points[index]=write(add(read(points[index]),delta,a.d));
}
static V direction(V *grid,int i,int n,int w){
 V a=sub(grid[i+(i%w!=w-1)],grid[i-(i%w!=0)]);
 V b=sub(grid[i+(i<n-w?w:0)],grid[i-(i>=w?w:0)]);
 return unit(cross(a,b));
}
static double sample(float *f,int i,int j,double s){
 int k=j*80+i;
 return f[k]+s*(f[k+(i==79?-79:1)]-f[k]);
}
static double limit(int i,double s,double y,double gap){
 double v=(y-.56)*100;
 if(v<0||v>=51)return 0;
 int j=(int)v;
 double t=v-j;
 double r=sample(field,i,j,s)*(1-t)+sample(field,i,j+1,s)*t;
 double l=gap>.02?sample(liner,i,j,s)*(1-t)+sample(liner,i,j+1,s)*t:0;
 return max(r+gap,l+.009);
}
static void contact(int i,int k,int w,double gap){
 V p=q[i];
 double r=sqrt(p.x*p.x+p.z*p.z);
 if(r<.04||p.y<.56||p.y>1.07)return;
 double u=80*(.5+angle(p.x,p.z)/6.283185307179586);
 if(u>=80)u=0;
 int a=(int)u;
 double s=u-a;
 double h=p.y,l=span[k],d=limit(a,s,h,gap)-r,fade=ramp(l/.072);
 if(d<0)return;
 double f=1+fade*max(0,min(.025,d))/r;
 p.x*=f;p.z*=f;
 q[i]=p;
}
void waist415(int start,int n,int w,double gap,int init){
 if(n>L||start<0||start+2*n>CAP||w<2||n%w||n<w*2)__builtin_trap();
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
 // Solve the upper tangent of the swept thigh in each pattern meridian.
 // A high step can put the knee above the waistband. A radial-only limit
 // cannot describe the supported part of the skirt in that pose.
 for(int j=0;j<w;j++){
  V pin=q[j];
  double r=sqrt(pin.x*pin.x+pin.z*pin.z);
  if(r<.02)continue;
  double ux=pin.x/r,uz=pin.z/r;
  double lift=-1,cut=span[start+n-w+j];
  for(int k=0;k<2;k++){
   V origin=legs[2*k],axis=sub(legs[2*k+1],origin);
   for(int b=0;b<10;b++){
    double t=b/9.;
    V d=sub(add(origin,axis,t),pin);
    double a=d.x*ux+d.z*uz,lateral=d.x*uz-d.z*ux;
    double rad=.096-.036*t+gap+.010;
    double sigma=rad*rad-lateral*lateral;
    if(sigma<=0||a<-.035)continue;
    double ll=a*a+d.y*d.y;
    if(ll<1e-7||ll>(cut+rad)*(cut+rad))continue;
    double h=sqrt(max(0,ll-sigma)),z=sqrt(sigma);
    if(h>cut){
     double along=(ll+cut*cut-sigma)/(2*cut);
     z=sqrt(max(0,ll-along*along));h=along;
    }
    double rise=(d.y*h+a*z)/ll;
    if(a*h<d.y*z)rise=d.y>0?1:-1;
    double strength=ramp(sigma/.0018)*ramp((a+.035)/.05);
    lift=max(lift,min(.76,strength*(1+rise)-1));
   }
  }
  normal[j]=(V){ux,lift,uz};
 }
 for(int j=0;j<w;j++){
  V pin=q[j];
  double y=normal[j].y;
  for(int k=j>4?j-4:0;k<w&&k<=j+4;k++)
   y=max(y,normal[k].y-.039*__builtin_abs(k-j));
  double x=sqrt(max(0,1-y*y)),mix=ramp((y+.95)/.55);
  V dir={normal[j].x*x,y,normal[j].z*x};
  for(int i=w+j;i<n;i+=w){
   V d=sub(q[i],pin);
   double l=span[start+i],d2=dot(d,d);
   if(d2>l*l)d=add((V){0},d,l/sqrt(d2));
   V raised=add((V){0},dir,l);
   V v=d.y>=raised.y?d:add(d,sub(raised,d),.965*mix);
   q[i]=add(pin,v,1);
  }
 }
 for(int pass=0;pass<2;pass++){
  if(!pass)for(int i=w;i<n;i++)contact(i,start+i,w,gap);
  for(int row=w;row<n;row+=w)strip(row,start,w,gap<.02?1.15:1,1);
  warp(start,n,w,pass?.99:.65);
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

#include "fit415.h"
void fit415(void){
 float *p=(float*)points;
 fit(p,0,3,57);
 strain(p);
}

// Match normals94 ordering including the Float32 rounding at each write.
static unsigned ix[6*CAP];
static P normals[CAP];
void *normal415(int n,int count){
 if(n==-1)return ix;
 if(n<0||n>CAP||count<0||count>6*CAP||count%3)__builtin_trap();
 for(int i=0;i<n;i++)normals[i]=(P){0,0,0};
 for(int j=0;j<count;j+=3){
  int i=ix[j],k=ix[j+1],l=ix[j+2];
  if((unsigned)i>=n||(unsigned)k>=n||(unsigned)l>=n)__builtin_trap();
  V b=read(points[k]);
  V d=cross(sub(read(points[l]),b),sub(read(points[i]),b));
  normals[i]=write(add(read(normals[i]),d,1));
  normals[k]=write(add(read(normals[k]),d,1));
  normals[l]=write(add(read(normals[l]),d,1));
 }
 for(int i=0;i<n;i++){
  V v=read(normals[i]);double l=len(v);
  if(l>0)normals[i]=write(add((V){0},v,1/l));
 }
 return normals;
}
