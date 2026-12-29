typedef struct {double x,y,z;} V;
#define min __builtin_wasm_min_f64
#define max __builtin_wasm_max_f64
#define abs __builtin_fabs
static double S(double a,double b,double x){
 double t=min(1,max(0,(x-a)/(b-a)));
 return t*t*(3-2*t);
}
static V transform(V v,double *m){
 double w=1/(m[3]*v.x+m[7]*v.y+m[11]*v.z+m[15]);
 return (V){(m[0]*v.x+m[4]*v.y+m[8]*v.z+m[12])*w,
            (m[1]*v.x+m[5]*v.y+m[9]*v.z+m[13])*w,
            (m[2]*v.x+m[6]*v.y+m[10]*v.z+m[14])*w};
}
static void edge(V *p,V *q,double len,double weight,int free){
 double x=q->x-p->x,y=q->y-p->y,z=q->z-p->z;
 double c=weight*(1-len/max(__builtin_sqrt(x*x+y*y+z*z),1e-7));
 double s=free?-.5*c:-c;
 q->x+=x*s;q->y+=y*s;q->z+=z*s;
 if(free){p->x+=x*(.5*c);p->y+=y*(.5*c);p->z+=z*(.5*c);}
}
void sleeve(V *grid,int cols,int rows,double pitch,double side,double *width,double *inv,double *pelvis){
 int stride=cols+1;
 for(int pass=0;pass<5;pass++)for(int j=1;j<=rows;j++)for(int i=0;i<=cols;i++){
  V *p=grid+j*stride+i;
  if(i)edge(p-1,p,width[i],.53,1);
  if(j>1)edge(p-2*stride,p,2*pitch,.16,j>2);
  edge(p-stride,p,pitch,.96,j>1);
  V t=transform(*p,inv);
  double skirt=(.198+.025*(1-S(.85,1.09,t.y)))*(1-S(1.09,1.29,t.y));
  double gap=skirt*(1-S(.105,.22,abs(t.z)))-side*t.x;
  if(gap>0){
   t.x+=side*gap*S(0,.105,j*pitch)*.45;
   *p=transform(t,pelvis);
  }
 }
}
typedef struct {double start,norm,need,w[4];} Contact;
void solve(double *d,double *active,double *next,int n,Contact *contacts,int count){
 for(int pass=0;pass<14;pass++){
  for(int i=0;i<n;i++)if(active[i]){
   double a=d[i<2?i:i-2],b=d[i+2<n?i+2:i];
   next[i]=max(-.016,.77*d[i]+.085*(a+b)+.06*d[i^1]-.002);
  }
  for(int i=0;i<n;i++)if(active[i])d[i]=next[i];
  for(int i=0;i<count;i++){
   Contact *c=contacts+i;
   double diff=c->need,*v=d+(int)c->start;
   for(int k=0;k<4;k++)if(c->w[k])diff-=c->w[k]*v[k];
   if(diff<=0)continue;
   for(int k=0;k<4;k++)if(c->w[k])v[k]=min(.042,v[k]+c->w[k]*diff/c->norm);
  }
 }
}
void raster(V *tri,int count,float *map,int W,int H){
 for(int k=0;k<W*H;k++)map[k]=0;
 for(int t=0;t<count;t++,tri+=3){
  V a=tri[0],b=tri[1],c=tri[2];
  double dx=b.x-a.x,dy=b.y-a.y,ex=c.x-a.x,ey=c.y-a.y,det=dx*ey-dy*ex;
  if(abs(det)<.00001||max(abs(dy),abs(ey))>120)continue;
  int l=max(0,__builtin_ceil(min(a.x,min(b.x,c.x)))),r=min(W-1,__builtin_floor(max(a.x,max(b.x,c.x))));
  int top=max(0,__builtin_ceil(min(a.y,min(b.y,c.y)))),bottom=min(H-1,__builtin_floor(max(a.y,max(b.y,c.y))));
  for(int j=top;j<=bottom;j++)for(int i=l;i<=r;i++){
   double u=((i-a.x)*ey-(j-a.y)*ex)/det,v=(dx*(j-a.y)-dy*(i-a.x))/det;
   if(u<0||v<0||u+v>1)continue;
   int k=j*W+i;
   map[k]=max(map[k],a.z*(1-u-v)+b.z*u+c.z*v);
  }
 }
}
// Contiguous leaves and left-first descent preserve the control's ray order.
typedef struct {V a,b,c;double sleeve;} Face;
typedef struct {V lo,hi;int first,end,left,right;} Box;
static V low(V a,V b){return (V){min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
static V high(V a,V b){return (V){max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
static V sub(V a,V b){return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static V cross(V a,V b){return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static const V pad={.046,.046,.046};
static Box boxes[65536];
static int used;
static Face *faces;
static int build(int l,int r){
 int i=used++;
 Box *p=boxes+i;
 if(r-l>8){
  int mid=(l+r)/2;
  p->left=build(l,mid);p->right=build(mid,r);
  p->lo=low(boxes[p->left].lo,boxes[p->right].lo);
  p->hi=high(boxes[p->left].hi,boxes[p->right].hi);
 }else{
  p->left=0;p->first=l;p->end=r;
  V lo={1e300,1e300,1e300},hi={-1e300,-1e300,-1e300};
  for(int j=l;j<r;j++){
   Face f=faces[j];
   lo=low(lo,low(f.a,low(f.b,f.c)));
   hi=high(hi,high(f.a,high(f.b,f.c)));
  }
  p->lo=sub(lo,(V){1e-9,1e-9,1e-9});
  p->hi=sub(hi,(V){-1e-9,-1e-9,-1e-9});
 }
 return i;
}
void refit(Face *src,int n){faces=src;used=0;build(0,n);}
static V origin,dir,inv,point;
static int skip;
static double nearest(int i,double d){
 Box *p=boxes+i;
 V a=sub(p->lo,origin),b=sub(p->hi,origin);
 double x=a.x*inv.x,y=a.y*inv.y,z=a.z*inv.z;
 double u=b.x*inv.x,v=b.y*inv.y,w=b.z*inv.z;
 if(max(0,max(min(x,u),max(min(y,v),min(z,w))))>
    min(d+1e-9,min(max(x,u),min(max(y,v),max(z,w)))))return d;
 if(p->left)return nearest(p->right,nearest(p->left,d));
 for(int j=p->first;j<p->end;j++){
  Face f=faces[j];
  if(skip&&f.sleeve)continue;
  V e=sub(f.b,f.a),h=sub(f.c,f.a),normal=cross(e,h);
  double det=dot(dir,normal),s=det>0?1:-1;
  if(det==0)continue;
  V t=sub(origin,f.a);
  double m=s*dot(dir,cross(t,h)),n=s*dot(dir,cross(e,t)),k=-s*dot(t,normal);
  if(m<0||n<0||m+n>abs(det)||k<0)continue;
  V lo=sub(low(f.a,low(f.b,f.c)),pad),hi=sub(high(f.a,high(f.b,f.c)),(V){-.046,-.046,-.046});
  if(point.x<lo.x||point.y<lo.y||point.z<lo.z||point.x>hi.x||point.y>hi.y||point.z>hi.z)continue;
  double r=k/abs(det);
  V delta=sub(origin,(V){dir.x*r+origin.x,dir.y*r+origin.y,dir.z*r+origin.z});
  d=min(d,__builtin_sqrt(dot(delta,delta)));
 }
 return d;
}
double query(double x,double y,double z,double a,double b,double c,double u,double v,double w,int omit,double d){
 point=(V){x,y,z};origin=(V){a,b,c};dir=(V){u,v,w};inv=(V){1/u,1/v,1/w};skip=omit;
 return nearest(0,d);
}
