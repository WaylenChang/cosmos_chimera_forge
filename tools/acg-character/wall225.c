// Keep the traversal order and double precision of the original offset-sphere solve.
static struct { V face[N],field[N],ref[N]; double gauge[N]; } wall225;
static unsigned char changed225[N];
__attribute__((export_name("wallBuffer225"))) void *wallBuffer225(void){return &wall225;}
static V tangent225(V v,int i){
 V n=wall225.field[i];
 return sub(v,scale(n,dot(n,v)));
}
static void restrict225(int i){
 V *v=&wall225.field[i],n=wall225.ref[i];
 double d=dot(*v,n);
 if(d<.6)*v=normalized(add(*v,scale(n,.6-d)));
}
static V grad225(V v,int i){
 return i<W||i>=N-W?(V){0}:tangent225(v,i);
}
static void step225(int i,V g,double s,int pass){
 if(!dot(g,g))return;
 V *v=&wall225.field[i];
 *v=normalized(add(*v,scale(g,s/wall225.gauge[i])));
 restrict225(i);
 changed225[i]=pass+1;
}
static void triangle225(int i,int j,int k,int pass,double inward){
 if(changed225[i]<pass&&changed225[j]<pass&&changed225[k]<pass)return;
 V *p=wall225.face,*u=wall225.field;
 V e=sub(p[j],p[i]),h=sub(p[k],p[i]),n=cross(e,h);
 double area=length(n);
 if(area<1e-12)return;
 n=scale(n,1/area);
 double dx=wall225.gauge[i],dy=wall225.gauge[j],dz=wall225.gauge[k];
 if(pass<9){
  double deficit=.78*(dx+dy+dz)-inward*(dx*dot(n,u[i])+dy*dot(n,u[j])+dz*dot(n,u[k]));
  if(deficit>0){
   V a=grad225(n,i),b=grad225(n,j),c=grad225(n,k);
   double t=.5*deficit/(.1+dot(a,a)+dot(b,b)+dot(c,c));
   double gain=inward*(t<.0007?t:.0007);
   step225(i,a,gain,pass);step225(j,b,gain,pass);step225(k,c,gain,pass);
  }
 }
 e=sub(add(e,scale(u[j],dy)),scale(u[i],dx));
 h=sub(add(h,scale(u[k],dz)),scale(u[i],dx));
 V b=cross(h,n);
 double error=.27*area-dot(e,b);
 if(error<=0)return;
 V c=cross(n,e),a=scale(add(b,c),-1);
 a=grad225(a,i);b=grad225(b,j);c=grad225(c,k);
 double gain=.9*error/(1e-10+dot(a,a)+dot(b,b)+dot(c,c));
 step225(i,a,gain,pass);step225(j,b,gain,pass);step225(k,c,gain,pass);
}
typedef struct {V normal,slope;double reserve,gap,rest;} Star225;
static double positive225(double x){return x>0?x:0;}
static void correct225(int i,double inward){
 const int ring[]={-W,1,W+1,W,-1,-W-1,-W};
 int start=i%W==W-1?3:0,end=i%W==0?3:6;
 V *p=wall225.face,*u=wall225.field;
 double *g=wall225.gauge,di=g[i],norm=0,loss=0;
 Star225 star[6];
 V direction={0};
 for(int t=start;t<end;t++){
  int j=i+ring[t],k=i+ring[t+1];
  Star225 *s=&star[t];
  V e=sub(p[j],p[i]),h=sub(p[k],p[i]),m=cross(e,h);
  double area=length(m);
  if(area<1e-12)return;
  m=scale(m,1/area);
  e=sub(add(e,scale(u[j],g[j])),scale(u[i],di));
  h=sub(add(h,scale(u[k],g[k])),scale(u[i],di));
  s->slope=cross(sub(e,h),m);
  s->reserve=positive225(dot(cross(e,h),m)-.08*area);
  s->normal=m=scale(m,inward);
  s->gap=di*dot(m,u[i])+g[j]*dot(m,u[j])+g[k]*dot(m,u[k]);
  s->rest=di+g[j]+g[k];
  double deficit=.78*s->rest-s->gap;
  if(deficit<=0)continue;
  direction=add(direction,scale(m,deficit));
  double d=dot(m,u[i]);
  norm+=1-d*d;loss+=deficit*deficit;
 }
 if(!loss)return;
 direction=scale(tangent225(direction,i),.85/(.05+norm));
 for(int pass=0;pass<4;pass++)for(int t=start;t<end;t++){
  Star225 s=star[t];
  double slack=dot(s.slope,direction)+s.reserve;
  double room=dot(s.normal,direction)+positive225(s.gap-.62*s.rest);
  if(room<0){
   V a=tangent225(s.normal,i);
   direction=add(direction,scale(a,-room/(dot(a,a)+1e-12)));
  }
  if(slack<0){
   V a=tangent225(s.slope,i);
   direction=add(direction,scale(a,-slack/(dot(a,a)+1e-12)));
  }
 }
 for(double factor=1;factor>.04;factor*=.5){
  V trial=normalized(add(u[i],scale(direction,factor/di)));
  if(dot(trial,wall225.ref[i])<.52)continue;
  V move=scale(sub(trial,u[i]),di);
  double next=0;
  for(int t=start;t<end;t++){
   Star225 s=star[t];
   double gap=s.gap+dot(s.normal,move);
   if(dot(s.slope,move)<-s.reserve-1e-14||gap<(s.gap<.62*s.rest?s.gap:.62*s.rest)-1e-12){next=loss;break;}
   double diff=positive225(.78*s.rest-gap);
   next+=diff*diff;
  }
  if(next<loss){u[i]=trial;return;}
 }
}
__attribute__((export_name("wallSolve225"))) void wallSolve225(double inward){
 for(int i=0;i<N;i++){changed225[i]=0;restrict225(i);}
 for(int pass=0;pass<12;pass++)for(int v=0;v<N-W;v++){
  int i=pass%2?N-W-1-v:v;
  if(i%W==W-1)continue;
  triangle225(i,i+1,i+W+1,pass,inward);
  triangle225(i,i+W+1,i+W,pass,inward);
 }
 for(int cycle=0;cycle<2;cycle++)for(int k=W;k<N-W;k++)correct225(cycle?N-1-k:k,inward);
}
