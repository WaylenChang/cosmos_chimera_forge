// Both panel jobs are independent until contact(). Preserve each scalar
// operation within a lane, including the tridiagonal recurrence.
#include <wasm_simd128.h>
#define weave342 scalar376
#include "weave342.c"
#undef weave342
typedef double Pair376 __attribute__((vector_size(16)));
typedef struct { Pair376 x,y,z; } P376;

static Pair376 two376(double a){return (Pair376){a,a};}
static P376 gather376(int i){
 V a=panels[0].p[i],b=panels[1].p[i];
 return (P376){{a.x,b.x},{a.y,b.y},{a.z,b.z}};
}
static void put376(int i,P376 p){
 panels[0].p[i]=(V){p.x[0],p.y[0],p.z[0]};
 panels[1].p[i]=(V){p.x[1],p.y[1],p.z[1]};
}
static P376 plus376(P376 a,P376 b){return (P376){a.x+b.x,a.y+b.y,a.z+b.z};}
static P376 minus376(P376 a,P376 b){return (P376){a.x-b.x,a.y-b.y,a.z-b.z};}
static P376 times376(P376 a,Pair376 b){return (P376){a.x*b,a.y*b,a.z*b};}
static Pair376 dot376(P376 a,P376 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static Pair376 choose376(Pair376 a,Pair376 b,Pair376 yes,Pair376 no){
 return (Pair376)wasm_v128_bitselect((v128_t)yes,(v128_t)no,wasm_f64x2_lt((v128_t)a,(v128_t)b));
}
static void yarn376(int start,int stride,int size,int warp,double compliance){
 P376 dir[W],previous=gather376(start);
 Pair376 x[W],inv[W],k[W],zero=two376(0);
 for(int j=1;j<size;j++){
  int b=start+j*stride;
  double wa=warp&&j==1?0:1;
  P376 current=gather376(b),d=minus376(current,previous);
  previous=current;
  Pair376 len=(Pair376)wasm_f64x2_sqrt((v128_t)dot376(d,d));
  Pair376 rest={lengths342[0][warp][b],lengths342[1][warp][b]};
  Pair376 tiny=two376(1e-9);
  dir[j]=times376(d,two376(1)/choose376(len,tiny,tiny,len));
  k[j]=j==1?zero:two376(-wa)*dot376(dir[j],dir[j-1]);
  inv[j]=two376(1)/(two376(wa+1+compliance)-(j==1?zero:k[j]*k[j]*inv[j-1]));
  x[j]=(two376(.52)*choose376(len,rest,two376(.06),two376(1))*(rest-len)-(j==1?zero:k[j]*x[j-1]))*inv[j];
 }
 Pair376 next=zero;
 for(int j=size-1;j>=1;j--){
  int b=start+j*stride;
  x[j]-=inv[j]*next;
  next=k[j]*x[j];
  P376 step=times376(dir[j],x[j]);
  put376(b,plus376(previous,step));
  if(!warp||j!=1)previous=minus376(gather376(b-stride),step);
 }
 if(!warp)put376(start,previous);
}
void weave342(void){
 for(int pass=0;pass<10;pass++){
  for(side=0;side<2;side++){
   V *p=data.p;
   for(int i=0;i<N;i++){
    int v=i>=W&&i<N-W?W:0,h=i%W&&i%W<W-1?1:0;
    V a=mix(p[i-v],p[i+v],data.ratios[i][0]);
    V b=mix(p[i-h],p[i+h],data.ratios[i][1]);
    tmp[i]=add(scale(sub(a,p[i]),.30),scale(sub(b,p[i]),.52));
   }
   for(int i=0;i<N;i++)p[i]=add(p[i],tmp[i]);
  }
  if(pass<7){
   for(int r=1;r<H;r++)yarn376(r*W,1,W,0,.025);
   for(int c=0;c<W;c++)yarn376(c,W,H,1,.015);
  }
  contact();
 }
}
