// Binary64 working coordinates. Match Three.js quaternion multiplication order.
typedef struct {double x,y,z;} V;
typedef struct {double x,y,z,w;} Q;
#define min __builtin_wasm_min_f64
#define max __builtin_wasm_max_f64
#define abs __builtin_fabs
#define sqrt __builtin_sqrt
__attribute__((import_module("env"),import_name("tanh98"))) double tanh98(double);
__attribute__((import_module("env"),import_name("sin98"))) double sin98(double);
__attribute__((import_module("env"),import_name("atan98"))) double atan98(double,double);
static double smooth(double u){u=min(1,max(0,u));return u*u*(3-2*u);}
static V add(V a,V b,double s){return (V){a.x+b.x*s,a.y+b.y*s,a.z+b.z*s};}
static V diff(V a,V b){return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static V lerp(V a,V b,double t){return add(a,diff(b,a),t);}
static double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V rotate(V p,Q q){
 double x=q.x,y=q.y,z=q.z,w=q.w;
 double a=w*p.x+y*p.z-z*p.y,b=w*p.y+z*p.x-x*p.z,c=w*p.z+x*p.y-y*p.x,d=-x*p.x-y*p.y-z*p.z;
 return (V){a*w+d*-x+b*-z-c*-y,b*w+d*-y+c*-x-a*-z,c*w+d*-z+a*-y-b*-x};
}
static V transform(V v,double *m){
 double w=1/(m[3]*v.x+m[7]*v.y+m[11]*v.z+m[15]);
 return (V){(m[0]*v.x+m[4]*v.y+m[8]*v.z+m[12])*w,
            (m[1]*v.x+m[5]*v.y+m[9]*v.z+m[13])*w,
            (m[2]*v.x+m[6]*v.y+m[10]*v.z+m[14])*w};
}
typedef struct {V origin;Q q;double top,fade,joint;V pivot;Q tail;} Accessory;
typedef struct {V p;double group,part;} Vertex;
static void draw(double *data,int begin,int end){
 Vertex *v=(Vertex*)data;
 for(int i=begin;i<end;i++){
  Accessory *a=(Accessory*)(data+(int)v[i].part);
  double d=a->top-v[i].p.y,t=a->fade?smooth(d/a->fade):1;
  if(!t)continue;
  double *m=data+(int)v[i].group;
  V u=diff(transform(v[i].p,m),a->origin);
  u=add(lerp(u,rotate(u,a->q),t),a->origin,1);
  if(a->joint){
   double f=smooth((d-a->joint*.65)/(a->joint*1.35-a->joint*.65));
   if(f)u=lerp(u,add(rotate(diff(u,a->pivot),a->tail),a->pivot,1),f);
  }
  v[i].p=transform(u,m+16);
 }
}
static Q interp(Q b,double t){
 if(t==1)return b;
 if(t==0)return (Q){0,0,0,1};
 if(b.w<0)b=(Q){-b.x,-b.y,-b.z,-b.w};
 if(b.w>=1)return (Q){0,0,0,1};
 double s=1-b.w*b.w;
 if(s<=__DBL_EPSILON__){
  Q a={t*b.x,t*b.y,t*b.z,1-t+t*b.w};
  double m=1/sqrt(a.x*a.x+a.y*a.y+a.z*a.z+a.w*a.w);
  return (Q){a.x*m,a.y*m,a.z*m,a.w*m};
 }
 double h=sqrt(s),angle=atan98(h,b.w),f=sin98(t*angle)/h;
 return (Q){b.x*f,b.y*f,b.z*f,sin98((1-t)*angle)/h+b.w*f};
}
static Q product(Q a,Q b){
 return (Q){a.x*b.w+a.w*b.x+a.y*b.z-a.z*b.y,
 a.y*b.w+a.w*b.y+a.z*b.x-a.x*b.z,
 a.z*b.w+a.w*b.z+a.x*b.y-a.y*b.x,
 a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z};
}
// The joint transforms are affine. Preserve the cofactor evaluation order,
// including the homogeneous division of the inverse.
static V unmix(double *rel,double t,V target,V point,double alpha){
 double m[16];
 for(int i=0;i<16;i++){double v=i%5==0;m[i]=v+(rel[i]-v)*t;}
 double a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],h=m[9],i=m[10],x=m[12],y=m[13],z=m[14],w=m[15];
 double A=-h*f*w+e*i*w,B=g*f*w-d*i*w,C=-g*e*w+d*h*w;
 double det=a*A+b*B+c*C;
 if(det<=.0001)return point;
 double k=1/det;
 double inv[16]={A*k,(h*c*w-b*i*w)*k,(-e*c*w+b*f*w)*k,0,
 B*k,(-g*c*w+a*i*w)*k,(d*c*w-a*f*w)*k,0,
 C*k,(g*b*w-a*h*w)*k,(-d*b*w+a*e*w)*k,0,
 (x*h*f-g*y*f-x*e*i+d*y*i+g*e*z-d*h*z)*k,
 (g*y*c-x*h*c+x*b*i-a*y*i-g*b*z+a*h*z)*k,
 (x*e*c-d*y*c-x*b*f+a*y*f+d*b*z-a*e*z)*k,
 (d*h*c-g*e*c+g*b*f-a*h*f-d*b*i+a*e*i)*k};
 return lerp(point,transform(target,inv),alpha);
}
typedef struct {V center,axis,inside,along,delta;Q half,twist;double cos,sin,gain,leg,rel[16];} Band;
typedef struct {V rest,point;double u,t,band;} Joint;
static void bend(double *data,int begin,int end){
 Joint *v=(Joint*)data;
 for(int j=begin;j<end;j++){
  Band *b=(Band*)(data+(int)v[j].band);
  double u=v[j].u,l=b->leg,s=b->sin,c=b->cos;
  double alpha=b->gain*smooth(((l?.273:.13)-abs(u))/(l?.067:.038));
  if(alpha<=0)continue;
  double f=smooth(.5+u/(l?.22:.15));
  Q q=product(b->half,interp(b->twist,f));
  V radial=rotate(add(diff(v[j].rest,b->center),b->axis,-u),q);
  double r=dot(radial,b->inside),width=max(.035,(l?.072:.044)*s/max(l?.20:.29,c));
  double h=tanh98(u/(r>0?width:(l?.060:.039))),k=tanh98(u/(l?.071:.047));
  double y=c*r+s*u*k+min(0,r)*(1-c)*(1-k*k)*.86;
  V p=add(add(b->center,radial,1),b->inside,y-r);
  p=add(add(p,b->along,c*u-s*r*h),b->delta,f);
  v[j].point=unmix(b->rel,v[j].t,p,v[j].point,alpha);
 }
}
// Contact grid samples are immutable at the interpolation knots.
// Each channel owns its own writes until the coupled strain passes.
static void fit(float *p,int begin,int end,int width){
 int n=width==57?2337:285,dx=width==57?4:7;
 float *rest=p+6*n,*d=rest+6*n,*tmp=d+6*n;
 for(int k=begin;k<end;k++){
  for(int i=0;i<n;i++){
   int a=i%width%dx,b=i/width%2,tl=i-a-b*width,tr=a?tl+dx:tl,bl=b?tl+width*2:tl,br=bl+tr-tl;
   double u=(double)a/dx,v=b*.5;
   #define val(x) ((double)p[3*(x)+k]-rest[3*(x)+k])
   double delta=(1-v)*((1-u)*val(tl)+u*val(tr))+v*((1-u)*val(bl)+u*val(br));
   p[3*i+k]=rest[3*i+k]+delta;
   p[3*(i+n)+k]=rest[3*(i+n)+k]+delta;
  }
  if(width!=57)continue;
  for(int i=k;i<6*n;i+=3)d[i]=p[i]-rest[i];
  for(int pass=0;pass<2;pass++){
   for(int i=k;i<6*n;i+=3){
    int row=i/171%41,col=i/3%57;
    double v=d[i],l=col?d[i-3]:v,r=col<56?d[i+3]:v;
    tmp[i]=row==0||row==40?.4*v+.3*(l+r):.32*v+.17*(l+r+d[i-171]+d[i+171]);
   }
   for(int i=k;i<6*n;i+=3)d[i]=tmp[i];
  }
 }
}
void strain(float *p){
 float *rest=p+14022,*d=rest+14022;
 for(int pass=0;pass<9;pass++)for(int j=0;j<2337;j++){
  int i=3*(pass%2?2336-j:j),row=i/171,col=i/3%57;
  if(row==0||row==40||col>=51)continue;
  for(int dir=0;dir<2;dir++){
   int h=i+(dir?171:3);
   double x=(double)d[h]-d[i],y=(double)d[h+1]-d[i+1],z=(double)d[h+2]-d[i+2],r=x*x+y*y+z*z;
   if(r<1e-9)continue;
   double a=(double)rest[h]-rest[i],b=(double)rest[h+1]-rest[i+1],c=(double)rest[h+2]-rest[i+2];
   double bound=.013*(a*a+b*b+c*c);
   if(r<=bound)continue;
   double k=.49*(1-sqrt(bound/r));
   d[i]+=k*x;d[i+1]+=k*y;d[i+2]+=k*z;
   d[h]-=k*x;d[h+1]-=k*y;d[h+2]-=k*z;
  }
 }
 for(int i=0;i<7011;i++){
  int row=i/171,col=i/3%57;
  double delta=.65*smooth(min(row,40-row)/7)*(1-smooth((col-36)/14.0))*d[i];
  p[i]=rest[i]+delta;p[i+7011]=rest[i+7011]+delta;
 }
}
void work(double *data,int mode,int begin,int end){
 if(mode==0)draw(data,begin,end);
 else if(mode==1)bend(data,begin,end);
 else fit((float*)data,begin,end,mode);
}
typedef struct {double i,j,x,y,limit;} Edge;
void tension(V *p,Edge *edges,int *lengths){
 for(int g=0;g<4;g++){
  int n=lengths[g];
  for(int pass=0;pass<6;pass++){
   for(int i=0;i<n;i++){
    Edge e=edges[pass%2?i:n-1-i];
    V *u=p+(int)e.i,*v=p+(int)e.j,d=diff(*v,*u);
    double r=sqrt(dot(d,d));
    if(r<=e.limit)continue;
    double t=.72*(r-e.limit)/r;
    d=(V){d.x*t,d.y*t,d.z*t};
    *u=add(*u,d,e.x);*v=add(*v,d,-e.y);
   }
   for(int row=0;row<=40;row+=40)for(int c=10;c<52;c++){
    int i=row*57+c;
    p[i+2337]=p[i]=lerp(p[i],p[i+2337],.5);
   }
  }
  edges+=n;
 }
}
