#include "weave342.c"

// A single support evaluation owns the scratch through both wall solves.
enum { Capacity359=32768 };
static struct {
 V face[2][N],field[2][N];
 double gauge[2][N];
 V origin,axis;
 double inv,offset[33];
 V points[Capacity359];
} pose359;

__attribute__((export_name("pose359"))) void *buffer359(void){return &pose359;}

static double ease359(double a,double b,double x){
 if(x<=a)return 0;
 if(x>=b)return 1;
 double t=(x-a)/(b-a);
 return t*t*(3-2*t);
}
static int lining359(int f,double sign){
 V *face=pose359.face[f],*other=pose359.face[1-f],*u=wall225.field;
 for(int i=0;i<N;i++){
  V a=sub(face[i+(i%W<W-1)],face[i-(i%W!=0)]);
  V b=i<W?sub(face[i+W],other[i+W]):i>=N-W?sub(other[i-W],face[i-W]):sub(face[i+W],face[i-W]);
  V n=cross(a,b);
  if(dot(n,n)<=1e-20)return 0;
  wall225.face[i]=face[i];
  wall225.gauge[i]=pose359.gauge[f][i];
  u[i]=wall225.ref[i]=normalized(scale(n,sign));
 }
 for(int pass=0;pass<3;pass++){
  for(int i=W;i<N-W;i++){
   V v=add(add(scale(u[i],2),u[i-W]),u[i+W]);
   if(i%W)v=add(v,u[i-1]);
   if(i%W<W-1)v=add(v,u[i+1]);
   tmp[i]=v;
  }
  for(int i=W;i<N-W;i++)if(dot(tmp[i],tmp[i])>1e-12)u[i]=normalized(tmp[i]);
 }
 wallSolve225(sign);
 for(int i=0;i<N;i++)pose359.field[f][i]=u[i];
 return 1;
}
__attribute__((export_name("support359"))) int support359(double left,double right){
 if(!lining359(0,left)||!lining359(1,right))return 0;
 V shift[W]={{0}};
 for(int c=0;c<W;c++)for(int f=0;f<2;f++)for(int i=c;i<N;i+=W){
  V p=add(pose359.face[f][i],scale(pose359.field[f][i],pose359.gauge[f][i]));
  V v=sub(p,pose359.origin);
  double t=dot(v,pose359.axis)*pose359.inv;
  if(t<0||t>=.86)continue;
  v=add(v,scale(pose359.axis,-t));
  double r=length(v);
  if(r>.077||r<.001)continue;
  v=scale(v,1/r);
  double outer=0;
  int b=(int)(t*32),lo=pose359.offset[b?b-1:0],hi=pose359.offset[b+2];
  if(lo<0||hi<lo||hi>Capacity359)__builtin_trap();
  for(int j=lo;j<hi;j++){
   V q=pose359.points[j];
   double d=dot(q,v);
   if(d>outer&&d*d>.976*dot(q,q))outer=d;
  }
  double limit=(outer+.003-r)*ease359(-1,.23,t)*(1-ease359(.72,.86,t));
  if(limit>.008)limit=.008;
  if(limit>0&&limit*limit>dot(shift[c],shift[c]))shift[c]=scale(v,limit);
 }
 for(int c=0;c<W;c++){
  V reaction=add(add(scale(shift[c],.6),scale(shift[c?c-1:0],.2)),scale(shift[c<W-1?c+1:c],.2));
  for(int f=0;f<2;f++)for(int i=c;i<N;i+=W)pose359.face[f][i]=add(pose359.face[f][i],reaction);
 }
 return 1;
}
