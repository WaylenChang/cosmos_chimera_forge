// Compile against the selected player's weave.c. Only the immutable pattern
// persists across calls. Positions, planes and both arm segments are current.
#include "weave.c"
static double lengths342[2][2][N];

void pattern342(int f){
 for(int i=0;i<N;i++){
  if(i%W)lengths342[f][0][i]=length(sub(panels[f].p[i-1],panels[f].p[i]));
  if(i>=W)lengths342[f][1][i]=length(sub(panels[f].p[i-W],panels[f].p[i]));
 }
}

static void yarn342(int start,int stride,int size,int warp,double compliance){
 V dir[W],*p=data.p;
 double x[W],inv[W],k[W];
 for(int j=1;j<size;j++){
  int b=start+j*stride,a=b-stride;
  double wa=warp&&j==1?0:1;
  V d=sub(p[b],p[a]);
  double len=length(d),rest=lengths342[side][warp][b];
  dir[j]=scale(d,1/(len<1e-9?1e-9:len));
  k[j]=j==1?0:-wa*dot(dir[j],dir[j-1]);
  inv[j]=1/(wa+1+compliance-(j==1?0:k[j]*k[j]*inv[j-1]));
  x[j]=(.52*(len<rest?.06:1)*(rest-len)-(j==1?0:k[j]*x[j-1]))*inv[j];
 }
 double next=0;
 for(int j=size-1;j>=1;j--){
  int b=start+j*stride;
  x[j]-=inv[j]*next;
  next=k[j]*x[j];
  V step=scale(dir[j],x[j]);
  if(!warp||j!=1)p[b-stride]=sub(p[b-stride],step);
  p[b]=add(p[b],step);
 }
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
   if(pass<7){
    for(int r=1;r<H;r++)yarn342(r*W,1,W,0,.025);
    for(int c=0;c<W;c++)yarn342(c,W,H,1,.015);
   }
  }
  contact();
 }
}
