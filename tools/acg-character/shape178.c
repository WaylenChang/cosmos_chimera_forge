// Fit a rigid copy of each rest triangle in its current tangent plane.
// The polar factor carries rotation without adding an artificial bend cost.
typedef struct {double l,x,y;} Cut178;
static Cut178 cuts178[2][2*N];
static void fit178(int i,int j,int k,int index,int setup){
 V *p=data.p;
 V a=sub(p[j],p[i]),b=sub(p[k],p[i]);
 Cut178 *q=&cuts178[side][index];
 if(setup){
  q->l=length(a);
  q->x=dot(a,b)/q->l;
  q->y=length(cross(a,b))/q->l;
  return;
 }
 V n=normalized(cross(a,b));
 // The centred rest covariance uses all three edges.
 V u=add(scale(a,2*q->l-q->x),scale(b,2*q->x-q->l));
 V v=scale(sub(scale(b,2),a),q->y);
 V axis=normalized(add(u,cross(v,n)));
 V other=cross(n,axis);
 V da=sub(scale(axis,q->l),a);
 V db=sub(add(scale(axis,q->x),scale(other,q->y)),b);
 V mean=scale(add(da,db),1./3.);
 tmp[i]=sub(tmp[i],mean);
 tmp[j]=add(tmp[j],sub(da,mean));
 tmp[k]=add(tmp[k],sub(db,mean));
}
static void relax178(int setup){
 for(int i=0;i<N;i++)tmp[i]=(V){0};
 for(int i=0;i<N-W;i++)if(i%W<W-1){
  fit178(i,i+1,i+W+1,2*i,setup);
  fit178(i,i+W+1,i+W,2*i+1,setup);
 }
 if(setup)return;
 for(int i=W;i<N-W;i++){
  int degree=i%W==0||i%W==W-1?3:6;
  double t=clamp((double)(i/W)/10,0,1);
  V shift=scale(tmp[i],mobility[side][i%W]*.85*t*t*(3-2*t)/degree);
  data.p[i]=add(data.p[i],shift);
 }
}
