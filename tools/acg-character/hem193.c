// Both faces contribute to one free hem. Keep the attached edge fixed.
static V save189[2][N];
static double rest189[2][W];
static double seam189(int c){
 double a=0;
 for(int f=0;f<2;f++)a+=length(sub(pattern179[f][N-W+c],pattern179[f][N-W+c-1]));
 return a*.5;
}
// Choose the last supporting contact in the attached half.
static int grain189(int c){
 V *p=data.p;
 int anchor=0;
 for(int r=20;r>0;r--){
  int i=r*W+c;
  V reaction=sub(clear(p[i],i),p[i]);
  if(dot(reaction,reaction)>1e-12){anchor=r;break;}
 }
 for(int k=0;k<=12;k++){
  double error=rest189[side][c],den=1e-10;
  // Contact direction depends on the sign of the full length residual.
  for(int i=W+c;i<N;i+=W)error-=length(sub(p[i],p[i-W]));
  if(__builtin_fabs(error)<.00008)return 1;
  V prev={0};
  for(int i=W+c;i<N;i+=W){
   V d=sub(p[i],p[i-W]);double len=length(d);

   V n=scale(d,1/(len+1e-12));
   if(i>=(anchor+2)*W){
    // Use the smooth deviation from the chord as a low bending-energy mode.
    double u=(double)(i/W-anchor-1)/(40-anchor);
    V g=sub(p[i-W],mix(p[anchor*W+c],p[N-W+c],u));
    V contact=sub(clear(p[i-W],i-W),p[i-W]);
    double dotg=dot(g,contact);
    if(dotg*error<0)g=sub(g,scale(contact,dotg/(dot(contact,contact)+1e-12)));
    tmp[i-W]=g;den+=dot(g,sub(prev,n));
   }
   prev=n;
  }
  if(k==12||den<1e-10)break;
  for(int i=(anchor+1)*W+c;i<N-W;i+=W)p[i]=add(p[i],scale(tmp[i],clamp(.9*error/den,-.65,.65)));
 }
 return 0;
}
static void hem189(void){
 V *hem=panels[0].p+N-W;
 double peak=0;
 for(int c=0;c<W;c++){
  if(length(sub(hem[c],panels[1].p[N-W+c]))>1e-9)return;
  if(c){double e=length(sub(hem[c],hem[c-1]))-seam189(c);if(e>peak)peak=e;}
 }
 if(peak<.006)return;
 for(int f=0;f<2;f++)for(int c=0;c<W;c++){
  double l=0;for(int i=c+W;i<N;i+=W)l+=pitch179[f][i];
  rest189[f][c]=l;
 }
 for(int it=0;it<24;it++){
  for(int c=0;c<W;c++)delta[c]=(V){0};
  for(int c=1;c<W;c++){
   V v=sub(hem[c],hem[c-1]);
   double l=length(v),extra=l-seam189(c);
   if(extra<=0)continue;
   V pull=scale(v,.33*extra/l);
   delta[c]=sub(delta[c],pull);delta[c-1]=add(delta[c-1],pull);
  }
  for(int c=0;c<W;c++){
   V v=delta[c];double l=length(v);
   if(l<.00001)continue;
   if(l>.002)v=scale(v,.002/l);
   for(side=0;side<2;side++){
    for(int i=c;i<N;i+=W)save189[side][i]=data.p[i];
    V a=sub(clear(add(hem[c],v),N-W+c),add(hem[c],v));
    if(dot(a,v)<0)v=sub(v,scale(a,dot(a,v)/(dot(a,a)+1e-12)));
   }
   // A taut return face can block a full step. Backtrack as a pair.
   for(int attempt=0;attempt<6;attempt++){
    int good=1;
    for(side=0;side<2;side++){
     for(int r=31;r<=40;r++){
      int i=r*W+c;double w=(r-30)*.1;
      data.p[i]=add(data.p[i],scale(v,w*w));
     }
     if(!grain189(c))good=0;
    }
    if(good)break;
    for(side=0;side<2;side++)for(int i=c;i<N;i+=W)data.p[i]=save189[side][i];
    v=scale(v,.5);
   }
  }
 }
}
