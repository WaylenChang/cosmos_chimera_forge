// Restore the common boundaries before projecting the two material paths.
// Preserve in-place traversal and interpolation order from the viewer.
static V lerp207(V x,V y,double u){return add(x,scale(sub(y,x),u));}
static void join207(int i){
 V p=lerp207(panels[0].p[i],panels[1].p[i],.5);
 panels[0].p[i]=panels[1].p[i]=p;
}
static double arc207(int c,int f){
 double sum=0;
 V *p=panels[f].p;
 for(int i=c+W;i<N;i+=W)sum+=length(sub(p[i],p[i-W]));
 return sum;
}
static void prepare207(int c,int hinge){
 int end=N-W+c;
 for(side=0;side<2;side++)
  for(int i=c;i<N;i+=W)data.p[i]=clear(data.p[i],i);
 join207(c);join207(end);
 for(int pass=0;!hinge&&pass<12;pass++){
  double ratio=0;
  for(int f=0;f<2;f++){
   double measured=arc207(c,f);
   ratio+=.5*path207.rest[f][c]/(measured<1e-9?1e-9:measured);
  }
  if(ratio>.998)break;
  for(side=0;side<2;side++){
   V *p=data.p;
   for(int i=c+W;i<=end;i+=W){
    if(i<end){
     V mid=lerp207(p[i-3*W<c?c:i-3*W],p[i+3*W>end?end:i+3*W],.5);
     p[i]=lerp207(p[i],mid,clamp(3*(1-ratio),0,.48));
    }
    p[i]=lerp207(p[i],p[c],clamp(.6*(1-ratio),0,.045));
    p[i]=clear(p[i],i);
   }
  }
  join207(end);
 }
}
static void finish207(int c){
 double best=1e100;
 V saved[2][H];
 int stale=0;
 for(int it=0;it<40;it++){
  double peak=0;
  for(int f=0;f<2;f++){
   double e=__builtin_fabs(path207.rest[f][c]-arc207(c,f));
   if(e>peak)peak=e;
  }
  if(peak<.00012)return;
  if(peak<best){
   best=peak;stale=0;
   for(int f=0;f<2;f++)for(int r=1;r<H;r++)saved[f][r]=panels[f].p[r*W+c];
  }else{
   for(int f=0;f<2;f++)for(int r=1;r<H;r++)panels[f].p[r*W+c]=saved[f][r];
   if(++stale==4)return;
  }
  if(it==39||!step207(c,1,.5/(1<<stale)))return;
 }
}
static void relax207(int c){
 V *p=data.p,dir[H],g[H],old[H];
 double best=1e100;
 for(int it=0;it<=12;it++){
  double sum=0,norm=0;
  for(int r=1,i=c+W;r<H;r++,i+=W){
   V edge=sub(p[i],p[i-W]);
   double l=length(edge);
   sum+=l;dir[r]=scale(edge,1/(l<1e-10?1e-10:l));
  }
  double err=path207.rest[side][c]-sum;
  if(__builtin_fabs(err)>=best){
   for(int r=15;r<40;r++)p[c+r*W]=old[r];
   return;
  }
  if(__builtin_fabs(err)<.00012||it==12)return;
  best=__builtin_fabs(err);
  for(int r=15;r<40;r++){
   g[r]=sub(dir[r],dir[r+1]);norm+=dot(g[r],g[r]);
  }
  double amount=clamp(.8*err/(norm+1e-5),-.0005,.0005);
  for(int r=15;r<40;r++){
   int i=c+r*W;
   old[r]=p[i];p[i]=clear(add(p[i],scale(g[r],amount)),i);
  }
 }
}
__attribute__((export_name("pair207"))) void pair207(int c,int hinge){
 double pad[2];
 for(int f=0;f<2;f++){
  pad[f]=panels[f].pad[c];panels[f].pad[c]=path207.pad[c];
 }
 prepare207(c,hinge);
 if(step207(c,24,1)==24&&hinge){
  finish207(c);
  for(side=0;side<2;side++)relax207(c);
 }
 for(int f=0;f<2;f++)panels[f].pad[c]=pad[f];
}
