// Longitudinal modes vanish on both sewn edges. Filter their forces
// across neighbouring yarns so a single fold cannot pull a spike.
enum { MODES=4 };
static double mode[MODES][H], mobility[2][W];
static V force[MODES][W];
void *modes177(void){return mode;}
void pattern177(int panel){
 side=panel;
 data.area=area176(panel);
 for(int c=0;c<W;c++){
  double span=0;
  for(int i=c+W;i<N;i+=W)span+=length(sub(data.p[i],data.p[i-W]));
  // Short sections follow the fitted tube. Let the free flare respond.
  double t=clamp((span-.23)/.15,0,1);
  mobility[panel][c]=t*t*(3-2*t);
 }
}
static void project177(int panel){
 double actual=area176(panel);
 double excess=data.area-actual;
 double err=excess-clamp(excess,-.015*data.area,.015*data.area);
 if(err==0)return;
 double norm=0;
 for(int m=0;m<MODES;m++){
  for(int c=0;c<W;c++){
   V v={0};
   for(int r=12;r<H-1;r++)v=add(v,scale(grad[r*W+c],mode[m][r]));
   tmp[c]=v;
  }
  for(int c=0;c<W;c++){
   V v={0};
   for(int k=-6;k<=6;k++)if(c+k>=0&&c+k<W)
    v=add(v,scale(tmp[c+k],7-(k<0?-k:k)));
   force[m][c]=scale(v,1./(49*(m+1)*(m+1)));
   norm+=dot(force[m][c],tmp[c]);
  }
 }
 double gain=.85*err/(norm+.00001);
 for(int c=0;c<W;c++)for(int r=12;r<H-1;r++){
  int i=r*W+c;
  V v={0};
  for(int m=0;m<MODES;m++)v=add(v,scale(force[m][c],gain*mode[m][r]));
  double len=length(v);
  if(len>.018)v=scale(v,.018/len);
  data.p[i]=add(data.p[i],scale(v,mobility[panel][c]));
 }
}
void spread177(void){
 project177(0);
 project177(1);
}
