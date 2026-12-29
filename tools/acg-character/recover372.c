// Release 326 recover317 after a current, clear thigh query.
#include "arm365.c"

int recover372(int n,int w,int faces){
 if(n<1||n>MAX||w<1||n%w||faces<0||faces>NF)__builtin_trap();
 topology(n,faces);
 int any=0,changed=0;
 for(int f=0;f<faces;f++)any|=mask[f]=flags347(f);
 if(!any)return 0;
 Path347 *m=paths347;
 init347(m,lining,pattern,w,n);
 // recover317 includes the pinned row in the horizontal budget.
 for(int i=1;i<w;i++)m->v[0]+=dist(lining[i],lining[i-1])-dist(pattern[i],pattern[i-1]);
 m->width=max(m->width,__builtin_fabs(m->v[0]));
 m->stretch=max(m->stretch,m->v[0]);
 for(int pass=0;pass<2;pass++)for(int j=w;j<n;j++){
  int i=pass?n-1-j+w:j,c=i%w,r=i/w;
  if(gauge[i]<1e-9)continue;
  V goal={0};
  int bad=0;
  for(int h=ends[i];h<ends[i+1];h++){
   int f=ids[h];
   if(!mask[f])continue;
   bad++;
   Triangle t=tri[f];
   V a=unit(mul(face(outer,t),t.sign));
   if(mask[f]&1)goal=add(goal,a);
   if(mask[f]&2){
    int l=i==t.i?t.j:i==t.j?t.k:t.i;
    int b=i==t.i?t.k:i==t.j?t.i:t.j;
    goal=add(goal,mul(unit(cross365(a,sub(lining[b],lining[l]))),t.sign));
   }
  }
  if(!bad||dot(goal,goal)<1e-12)continue;
  double u=vertical347(lining,i,w,n),v=horizontal347(lining,i,c,w);
  V old=lining[i],direction=unit(sub(old,outer[i]));
  goal=unit(goal);
  const double steps[]={.18,.4,.7,1};
  for(int k=0;k<4;k++){
   V d=add(direction,mul(sub(goal,direction),steps[k]));
   if(dot(d,d)<1e-12)continue;
   lining[i]=add(resize(d,gauge[i]),outer[i]);
   double vertical=m->u[c]+vertical347(lining,i,w,n)-u;
   double horizontal=m->v[r]+horizontal347(lining,i,c,w)-v;
   int gain=0;
   if(__builtin_fabs(vertical)<=m->warp+.00005&&__builtin_fabs(horizontal)<=m->width+.0001&&horizontal<=m->stretch+.00005){
    for(int h=ends[i];h<ends[i+1];h++){
     int f=ids[h],now=flags347(f);
     if(now&~mask[f]){gain=0;break;}
     gain+=mask[f]-now;
    }
   }
   if(gain){
    m->u[c]=vertical;m->v[r]=horizontal;changed=1;
    for(int h=ends[i];h<ends[i+1];h++)mask[ids[h]]=flags347(ids[h]);
    break;
   }
   lining[i]=old;
  }
 }
 return changed;
}
