// Double precision, with the operation order of the 167 reference solver.
enum { W=57, H=41, N=W*H, M=9 };
typedef struct { double x,y,z; } V;
typedef struct {
 V p[N];
 double shape[M][W], weight[M], target[H], fade[H], ratios[N][2];
 V plane[N],bias[N];
 double bound[N],pad[W],arm[14],area;
} Panel;
static Panel panels[2];
static int side;
#define data panels[side]
static V tmp[N],grad[N],delta[N];
void *buffer(int f){return &panels[f];}
static V add(V a,V b){return (V){a.x+b.x,a.y+b.y,a.z+b.z};}
static V sub(V a,V b){return (V){a.x-b.x,a.y-b.y,a.z-b.z};}
static V scale(V a,double s){return (V){a.x*s,a.y*s,a.z*s};}
static V mix(V a,V b,double s){return add(a,scale(sub(b,a),s));}
static V cross(V a,V b){return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static double length(V a){return __builtin_sqrt(dot(a,a));}
static double clamp(double x,double a,double b){return x<a?a:x>b?b:x;}
void tension(void){
 V *p=data.p;
 for(int r=0;r<H;r++){
  V d[W],force[M];
  int start=r*W;
  double total=0,norm=.03;
  for(int c=1;c<W;c++){
   V v=sub(p[start+c],p[start+c-1]);
   double n=length(v);
   d[c]=scale(v,1/(n<1e-9?1e-9:n));total+=n;
  }
  for(int m=0;m<M;m++){
   V v={0};
   for(int c=1;c<W;c++)v=add(v,scale(d[c],data.shape[m][c]-data.shape[m][c-1]));
   force[m]=v;norm+=dot(v,v)*data.weight[m];
  }
  double s=clamp((data.target[r]-total)*.72/norm,-.008,.012);
  for(int c=0;c<W;c++){
   V v={0};
   for(int m=0;m<M;m++)v=add(v,scale(force[m],data.shape[m][c]*s*data.weight[m]));
   tmp[start+c]=v;
  }
 }
 for(int i=0;i<N;i++){
  int l=i<W?i:i-W,h=i>=N-W?i:i+W;
  V v={0};
  for(int j=l;j<=h;j+=W)v=add(v,tmp[j]);
  p[i]=add(p[i],scale(v,1./(1+(h-l)/W)));
 }
}
static double triangle(int a,int b,int c){
 V *p=data.p;
 V u=sub(p[b],p[a]),v=sub(p[c],p[a]),n=cross(u,v);
 double area=length(n);
 n=scale(n,1/(area<1e-10?1e-10:area));
 V f=cross(v,n);
 grad[b]=add(grad[b],f);grad[a]=sub(grad[a],f);
 f=cross(n,u);
 grad[c]=add(grad[c],f);grad[a]=sub(grad[a],f);
 return area;
}
static V filter(V *field,int i,int stride,int index,int size){
 V v={0};
 for(int k=-4;k<=4;k++)if(index+k>=0&&index+k<size)
  v=add(v,scale(field[i+k*stride],(5-(k<0?-k:k))/25.));
 return v;
}
void pressure(double rest){
 V *p=data.p;
 double sum=0,norm=0;
 for(int i=0;i<N;i++)grad[i]=(V){0};
 for(int i=0;i<N-W;i++)if(i%W<W-1){
  sum+=triangle(i,i+1,i+W);
  sum+=triangle(i+W+1,i+W,i+1);
 }
 for(int i=0;i<N;i++)tmp[i]=filter(grad,i,1,i%W,W);
 for(int i=0;i<N;i++){
  delta[i]=filter(tmp,i,W,i/W,H);
  norm+=dot(delta[i],grad[i]);
 }
 double s=clamp(.42*(rest-sum)/(norm<1e-9?1e-9:norm),-.8,.8);
 for(int i=0;i<N;i++)p[i]=add(p[i],scale(delta[i],s*data.fade[i/W]));
 for(int i=0;i<N;i++){
  int v=i>=W&&i<N-W?W:0,h=i%W&&i%W<W-1?1:0;
  V a=mix(p[i-v],p[i+v],data.ratios[i][0]);
  V b=mix(p[i-h],p[i+h],data.ratios[i][1]);
  tmp[i]=add(scale(sub(a,p[i]),.30),scale(sub(b,p[i]),.52));
 }
 for(int i=0;i<N;i++)p[i]=add(p[i],tmp[i]);
}
static V normalized(V v){
 double n=length(v);
 return scale(v,n?1/n:1);
}
static V clear(V x,int i){
 const double *a=data.arm;
 V elbow={a[7],a[8],a[9]};
 V plane=data.plane[i];
 double gap=dot(sub(x,elbow),plane);
 if(gap<data.bound[i])x=add(x,scale(plane,data.bound[i]-gap));
 for(int k=0;k<2;k++,a+=7){
  V o={a[0],a[1],a[2]},axis={a[3],a[4],a[5]};
  V n=sub(x,o);
  double t=clamp(dot(n,axis)*a[6],0,1);
  n=add(n,scale(axis,-t));
  double u=clamp(t/.48,0,1);
  double radius=data.pad[i%W]+((k?.004:.002)*t*t+(k?.041-.012*t:.044+.016*(1-u*u*(3-2*u))-.003*t));
  if(dot(n,n)>=radius*radius)continue;
  double len=length(n);
  if(len<radius*.65)n=add(n,scale(data.bias[i],radius*.65-len));
  x=add(add(o,scale(axis,t)),scale(normalized(n),radius));
 }
 return x;
}
static void contact(void){
 for(side=0;side<2;side++)
  for(int i=0;i<N;i++)data.p[i]=clear(data.p[i],i);
 side=0;
 for(int i=N-W;i<N;i++)
  panels[1].p[i]=data.p[i]=clear(mix(data.p[i],panels[1].p[i],.5),i);
}
void balance(void){
 for(side=0;side<2;side++)tension();
 contact();
 for(side=0;side<2;side++)pressure(data.area);
 contact();
}
