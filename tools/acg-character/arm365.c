#ifndef LIMIT365
#define LIMIT365 32768
#include "ring360.c"
#else
#include "strip329.c"
#endif

// Each sleeve owns a private instance. Preserve Release triangle ids even
// when tree traversal visits a later triangle first.
enum { ARM365=LIMIT365, TREE365=LIMIT365/2, WALL365=4*2337, FACE365=24576 };
typedef struct {V lo,hi;} Bounds365;
typedef struct {int a,b,c,id;} Tri365;
typedef struct {Bounds365 box; int first,end,skip;} Node365;
static V body365[ARM365],cloth365[WALL365],before365[WALL365];
static Tri365 arm365[ARM365],wall365[FACE365];
static Bounds365 bounds365[ARM365];
static Node365 tree365[TREE365];
static int active365[57],dirty365[WALL365],hits365[FACE365][2],end365;

void *buf365(int index){
 switch(index){
 case 0:return body365;
 case 1:return arm365;
 case 2:return cloth365;
 case 3:return wall365;
 case 4:return active365;
 case 5:return hits365;
 default:__builtin_trap();
 }
}
static V lower365(V a,V b){return (V){min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}
static V upper365(V a,V b){return (V){max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
static Bounds365 box365(V a,V b,V c){
 return (Bounds365){lower365(lower365(a,b),c),upper365(upper365(a,b),c)};
}
static int overlap365(Bounds365 a,Bounds365 b){
 return !(a.lo.x>b.hi.x||a.hi.x<b.lo.x||a.lo.y>b.hi.y||a.hi.y<b.lo.y||a.lo.z>b.hi.z||a.hi.z<b.lo.z);
}
static Bounds365 merge365(Bounds365 a,Bounds365 b){
 return (Bounds365){lower365(a.lo,b.lo),upper365(a.hi,b.hi)};
}
static Bounds365 build365(int first,int end){
 if(end365>=TREE365)__builtin_trap();
 Node365 *node=tree365+end365++;
 if(end-first>6){
  int mid=first+(end-first)/2;
  Bounds365 a=build365(first,mid);
  node->box=merge365(a,build365(mid,end));
  node->first=node->end=0;
 }else{
  node->first=first;node->end=end;
  node->box=bounds365[first];
  for(int i=first+1;i<end;i++)node->box=merge365(node->box,bounds365[i]);
 }
 node->skip=end365;
 return node->box;
}
void refit365(int count,int points){
 if(count<1||count>ARM365||points<1||points>ARM365)__builtin_trap();
 for(int i=0;i<count;i++){
  Tri365 q=arm365[i];
  if((unsigned)q.a>=points||(unsigned)q.b>=points||(unsigned)q.c>=points||(unsigned)q.id>=count)__builtin_trap();
  bounds365[i]=box365(body365[q.a],body365[q.b],body365[q.c]);
 }
 end365=0;
 build365(0,count);
}
static V cross365(V a,V b){
 return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};
}
static int pierce365(V a,V b,V x,V y,V z){
 V dir=sub(b,a),e=sub(y,x),f=sub(z,x),n=cross365(e,f);
 double det=dot(dir,n),sign=1;
 if(det<0){sign=-1;det=-det;}else if(!(det>0))return 0;
 V d=sub(a,x);
 double u=sign*dot(dir,cross365(d,f));
 if(u<0)return 0;
 double v=sign*dot(dir,cross365(e,d));
 if(v<0||u+v>det)return 0;
 double t=-sign*dot(d,n);
 if(t<0)return 0;
 V delta=sub(a,add(mul(dir,t/det),a));
 return dot(delta,delta)<dot(dir,dir);
}
static int visit365(V a,V b,V c){
 Bounds365 box=box365(a,b,c);
 int best=ARM365;
 for(int i=0;i<end365;){
  Node365 *node=tree365+i;
  if(!overlap365(node->box,box)){i=node->skip;continue;}
  i++;
  for(int j=node->first;j<node->end;j++){
   Tri365 q=arm365[j];
   if(q.id>=best||!overlap365(bounds365[j],box))continue;
   V x=body365[q.a],y=body365[q.b],z=body365[q.c];
   if(pierce365(a,b,x,y,z)||pierce365(b,c,x,y,z)||pierce365(c,a,x,y,z)||
      pierce365(x,y,a,b,c)||pierce365(y,z,a,b,c)||pierce365(z,x,a,b,c))best=q.id;
  }
 }
 return best;
}
#ifdef GROUP378
#include "groups378.h"
#endif
int check365(int count,int activeOnly,int probe,int reuse){
 if(!end365||count<0||count>FACE365)__builtin_trap();
 if(probe)for(int i=0;i<WALL365;i++){
  V a=before365[i],b=cloth365[i];
  union { V v; unsigned long long bits[3]; } x={a},y={b};
  dirty365[i]=(x.bits[0]!=y.bits[0])|(x.bits[1]!=y.bits[1])|(x.bits[2]!=y.bits[2]);
  before365[i]=b;
 }
#ifdef GROUP378
 return groups378(count,activeOnly,reuse);
#else
 int hits=0;
 for(int i=0;i<count;i++){
  Tri365 t=wall365[i];
  if((unsigned)t.a>=WALL365||(unsigned)t.b>=WALL365||(unsigned)t.c>=WALL365)__builtin_trap();
  if(reuse&&!(dirty365[t.a]|dirty365[t.b]|dirty365[t.c]))continue;
  if(activeOnly&&!(active365[t.a%57]|active365[t.b%57]|active365[t.c%57]))continue;
  int id=visit365(cloth365[t.a],cloth365[t.b],cloth365[t.c]);
  if(id==ARM365)continue;
  hits365[hits][0]=i;hits365[hits++][1]=id;
 }
 return hits;
#endif
}
