// The caller owns the fixed-step integrator, velocity and slip history.
// Project all six sweeps of one substep before returning to that integrator.
#include "waist351.c"
#define IMPORT362(symbol) __attribute__((import_module("env"),import_name(#symbol)))
IMPORT362(hypot2) double hypot2(double,double);
IMPORT362(hypot3) double hypot3(double,double,double);
IMPORT362(angle) double angle(double,double);
typedef struct {
 V target;
 double vertical,hasBase;
 V base,velocity;
 double loaded,load;
 V normal,relative;
} State362;
static State362 state362[512];
static double matrices362[48];
static float fields362[2][4160];

void *buffer362(int k){
 if(k==0)return state362;
 if(k==1)return matrices362;
 return fields362;
}
static V rotate362(V a,const double *m){
 return (V){a.x*m[0]+a.y*m[4]+a.z*m[8],
            a.x*m[1]+a.y*m[5]+a.z*m[9],
            a.x*m[2]+a.y*m[6]+a.z*m[10]};
}
static V world362(V a,const double *m){
 V p=rotate362(a,m);
 return mul(add(p,(V){m[12],m[13],m[14]}),1/(a.x*m[3]+a.y*m[7]+a.z*m[11]+m[15]));
}
static double sample362(int i,double t){
 return fields362[0][i]*(1-t)+fields362[1][i]*t;
}
static double line362(int a,int b,double u,double t){
 return sample362(b*80+(a+80)%80,t)*(1-u+a)+sample362(b*80+(a+81)%80,t)*(u-a);
}
static void slide362(int i,double t,double gap,int slip,double h){
 State362 *s=state362+i;
 double *hip=matrices362,*back=hip+16;
 V x=world362(nodes351[i],hip);
 double r=hypot2(x.x,x.z),v=(x.y-.56)*100;
 if(r<.025||v<1||v>=50)return;
 double u=80*(.5+angle(x.x,x.z)/6.283185307179586);
 int a=(int)__builtin_floor(u),b=(int)__builtin_floor(v);
 double radius=line362(a,b,u,t)*(1-v+b)+line362(a,b+1,u,t)*(v-b);
 double f=min(1,max(0,(radius-.215)/(.265-.215))),load=f*f*(3-2*f);
 if(!load)return;
 double depth=radius+gap-r;
 int layer=0;
 if(s->hasBase){
  V p=world362(s->base,hip);
  double d=(x.x*p.x+x.z*p.z)/r+.006-r;
  layer=d>depth;
  depth=max(depth,d);
 }
 if(depth<=0)return;
 double slope=max(0,min(3,(line362(a,b-1,u,t)-line362(a,b+1,u,t))*50));
 V n={x.x/r,slope,x.z/r};
 double correction=load*min(depth,gap==.009?.002:.0004);
 x=add(x,mul(n,correction/dot(n,n)));
 nodes351[i]=world362(x,back);
 s->loaded=1;
 if(slip){
  s->normal=unit(rotate362(n,back));
  s->load+=correction/length(n);
  s->relative=layer?s->velocity:mul(sub(world362(x,back+16),nodes351[i]),-1/h);
 }
}
void project362(int links,int columns,int count,double t,double gap,int slip,double h){
 if(count!=10*columns||(columns!=3&&columns!=8&&columns!=32))__builtin_trap();
 for(int i=columns;i<count;i++)state362[i].load=state362[i].loaded=0;
 for(int pass=0;pass<6;pass++){
  project351(links,columns,count,pass%2);
  for(int i=columns;i<count;i++){
   State362 *s=state362+i;
   int r=i/columns;
   double reach=.003+.042*r/9+(s->loaded?.008*r/9:0);
   V d=sub(nodes351[i],s->target);
   double lift=columns>3?min(1,s->vertical+s->loaded):0;
   double travel=reach+.085*lift*r/9;
   double l=lift?hypot3(d.x,d.z,d.y*reach/travel):length(d);
   if(l>reach)nodes351[i]=add(s->target,mul(d,reach/l));
   else if(pass==5&&!s->loaded)nodes351[i]=add(nodes351[i],mul(d,-.012));
   if(gap)slide362(i,t,gap,slip,h);
  }
 }
}
