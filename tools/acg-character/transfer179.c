// Tangential redistribution at fixed yarn length. The two neighbouring
// vertices are the foci of a spheroid through the vertex being solved.
static V pattern179[2][N];
static double pitch179[2][N];
static void init179(int panel){
 for(int i=0;i<N;i++){
  pattern179[panel][i]=data.p[i];
  if(i>=W)pitch179[panel][i]=length(sub(data.p[i],data.p[i-W]));
 }
}
typedef struct {double force,stiff; V normal[6]; int count;} Star179;
static void pressure179(Star179 *s,int i,int j,int k,V axis){
 V *p=data.p,*ref=pattern179[side];
 V a=sub(p[j],p[i]),b=sub(p[k],p[i]),n=cross(a,b);
 double area=length(n),rest=length(cross(sub(ref[j],ref[i]),sub(ref[k],ref[i])));
 double rate=dot(cross(scale(n,1/(area>1e-10?area:1e-10)),sub(a,b)),axis);
 double weight=.6/(rest>1e-6?rest:1e-6);
 s->force+=(area-rest)*rate*weight;
 s->stiff+=rate*rate*weight;
 s->normal[s->count++]=n;
}
static int safe179(V x,V n,int j,int k){
 V m=cross(sub(data.p[j],x),sub(data.p[k],x));
 return dot(m,n)>.35*dot(n,n)&&dot(m,n)>.99*length(m)*length(n);
}
static void transfer179(int i){
 V *p=data.p;
 V x=p[i],a=p[i-W],b=p[i+W],axis=sub(b,a);
 double d=length(axis);
 if(d<1e-8)return;
 axis=scale(axis,1/d);
 double l=length(sub(x,a)),h=length(sub(x,b)),sum=l+h;
 double *pitch=pitch179[side],old=(l-h)/d;
 double target=clamp(sum*(pitch[i]-pitch[i+W])/(d*(pitch[i]+pitch[i+W])),-1,1);
 Star179 s;
 s.force=.5*(target-old)*d;s.stiff=1;s.count=0;
 int ring[]={i-W,i+1,i+W+1,i+W,i-1,i-W-1,i-W};
 int start=i%W==W-1?3:0,end=i%W==0?3:6;
 for(int j=start;j<end;j++)pressure179(&s,i,ring[j],ring[j+1],axis);
 double step=clamp(.6*s.force/s.stiff,-.002,.002);
 double c=clamp(old+2*step/sum,-.999999,.999999);
 V radial=sub(x,a);
 radial=sub(radial,scale(axis,dot(radial,axis)));
 double radius=.5*__builtin_sqrt((sum>d?sum-d:0)*(sum+d)*(1-c*c));
 if(dot(radial,radial)<1e-22&&radius>1e-9)return;
 V next=add(add(a,scale(axis,.5*(d+sum*c))),scale(normalized(radial),radius));
 for(int j=start;j<end;j++)if(!safe179(next,s.normal[j-start],ring[j],ring[j+1]))return;
 if(length(sub(clear(next,i),next))<1e-9)p[i]=next;
}
void redistribute179(void){
 for(side=0;side<2;side++)for(int pass=0;pass<6;pass++)
  for(int parity=0;parity<2;parity++)for(int r=1+parity;r<40;r+=2)
   for(int c=0;c<W;c++)transfer179(r*W+(pass%2?W-1-c:c));
}
