// Seven smooth displacement modes on the paired cut. JS supplies the same
// precomputed basis as the reference, including its trigonometric rounding.
typedef struct {
 double unit[H],weights[7][H],inv[7],rest[2][W],pad[W];
} Path207;
static Path207 path207;
__attribute__((export_name("pathBuffer207"))) void *pathBuffer207(void){return &path207;}

static int step207(int c,int limit,double gain){
 V dir[2][H],g[2],force[2][7];
 double error[2],norm[2];
 for(int pass=0;pass<limit;pass++){
  for(int f=0;f<2;f++){
   V *p=panels[f].p;
   double sum=0;
   for(int r=1,i=W+c;r<H;r++,i+=W){
    V e=sub(p[i],p[i-W]);
    double l=length(e);
    dir[f][r]=scale(e,1/(l<1e-10?1e-10:l));
    sum+=l;
   }
   error[f]=path207.rest[f][c]-sum;
  }
  if(__builtin_fabs(error[0])<.00012&&__builtin_fabs(error[1])<.00012)return pass;
  for(int f=0;f<2;f++){
   V v={0};
   for(int r=1;r<H;r++)v=add(v,scale(dir[f][r],path207.unit[r]-path207.unit[r-1]));
   g[f]=v;
   norm[f]=dot(v,v)*.04+.0004;
   for(int m=0;m<7;m++){
    v=(V){0};
    double *w=path207.weights[m];
    for(int r=1;r<H;r++)v=add(v,scale(dir[f][r],w[r]-w[r-1]));
    force[f][m]=v;
    norm[f]+=dot(v,v)*path207.inv[m];
   }
  }
  double k=.04*dot(g[0],g[1]),det=norm[0]*norm[1]-k*k;
  double multiplier[2];
  V tip={0};
  for(int f=0;f<2;f++){
   multiplier[f]=gain*clamp((norm[1-f]*error[f]-k*error[1-f])/det,-.12,.12);
   tip=add(tip,scale(g[f],.04*multiplier[f]));
  }
  for(side=0;side<2;side++){
   for(int r=1,i=c+W;r<H;r++,i+=W){
    V pt=add(data.p[i],scale(tip,path207.unit[r]));
    for(int m=0;m<7;m++){
     double t=path207.weights[m][r]*multiplier[side]*path207.inv[m];
     pt=add(pt,scale(force[side][m],t));
    }
    data.p[i]=clear(pt,i);
   }
  }
  panels[1].p[N-W+c]=panels[0].p[N-W+c];
 }
 return limit;
}
