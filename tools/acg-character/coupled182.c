// Project both material directions and rendered area on the same displacement.
// Columns are disjoint, as are rows, so each family has a diagonal Gram matrix.
static V warp182[N],weft182[N],contact182[N],old182[N];
static double col182[W],row182[H],norm182[N];
static V tangent182(V v,int i){
 V n=contact182[i];
 return sub(v,scale(n,dot(n,v)));
}
static double link182(int i,int j,V *g,double w){
 V *p=data.p,*q=pattern179[side];
 V d=sub(p[i],p[j]);
 double l=length(d),rest=length(sub(q[i],q[j]));
 V n=scale(d,1/(l+1e-12));
 if(g){g[i]=add(g[i],n);g[j]=sub(g[j],n);}
 double extra=w*5*clamp(l/(rest+1e-12)-1.4,0,6);
 norm182[i]+=extra;norm182[j]+=extra;
 V force=scale(n,(w+extra)*(l-rest));
 delta[i]=sub(delta[i],force);delta[j]=add(delta[j],force);
 return rest-l;
}
// Bend neighbouring triangles toward their common tangent. The distance
// gradient is evaluated on the rendered diagonal, including the binding.
static V field182[N];
static void collect182(int i,int j,int k){
 V *p=data.p;
 V n=normalized(cross(sub(p[j],p[i]),sub(p[k],p[i])));
 field182[i]=add(field182[i],n);
 field182[j]=add(field182[j],n);
 field182[k]=add(field182[k],n);
}
static void bend182(int i,int j,int k,V u,V v,V n,double l,double rest){
 V goal=normalized(add(field182[i],add(field182[j],field182[k])));
 V dn=sub(goal,scale(n,dot(n,goal)));
 double gain=.9*rest/(l+.15*rest);
 V a=scale(cross(v,dn),gain),b=scale(cross(dn,u),gain);
 delta[i]=sub(delta[i],add(a,b));
 delta[j]=add(delta[j],a);
 delta[k]=add(delta[k],b);
}
static void normals182(void){
 for(int i=0;i<N;i++)field182[i]=(V){0};
 for(int i=W;i<N;i++)if(i%W){
  collect182(i-W-1,i-W,i);
  collect182(i-W-1,i,i-1);
 }
}
static double face182(int i,int j,int k){
 V *q=pattern179[side],*p=data.p;
 V u=sub(p[j],p[i]),v=sub(p[k],p[i]),n=cross(u,v);
 double rest=length(cross(sub(q[j],q[i]),sub(q[k],q[i]))),l=length(n);
 n=scale(n,1/(l+1e-14));
 V a=cross(v,n),b=cross(n,u);
 bend182(i,j,k,u,v,n,l,rest); V g[]={scale(add(a,b),-1),a,b};
 int ids[]={i,j,k};
 double rate=1*(rest-l)/(rest+1e-10);
 for(int t=0;t<3;t++){
  int h=ids[t];
  grad[h]=add(grad[h],g[t]);
  delta[h]=add(delta[h],scale(g[t],rate));
  norm182[h]+=1*dot(g[t],g[t])/(rest+1e-10);
 }
 return rest-l;
}
static void project182(int i,int end,int stride,V *field,double error,double gain){
 double den=1e-12;
 for(int k=i;k<end;k+=stride){
  error-=dot(field[k],delta[k]);
  den+=dot(field[k],field[k]);
 }
 double mult=clamp(error/den,-.05,.05)*gain;
 for(int k=i;k<end;k+=stride)delta[k]=add(delta[k],scale(field[k],mult));
}
static void solve182(void){
 V *p=data.p;
 for(int it=0;it<10;it++){
  normals182();double area=0;
  for(int c=0;c<W;c++)col182[c]=0;
  for(int r=0;r<H;r++)row182[r]=0;
  for(int i=0;i<N;i++){
   old182[i]=p[i];
   warp182[i]=weft182[i]=grad[i]=delta[i]=(V){0};
   norm182[i]=4.5;
   contact182[i]=normalized(sub(clear(p[i],i),p[i]));
  }
  for(int i=0;i<N;i++){
   if(i>=W)col182[i%W]+=link182(i,i-W,warp182,1);
   if(i%W)row182[i/W]+=link182(i,i-1,weft182,1);
   if(i>=W&&i%W){
    link182(i,i-W-1,0,.15);link182(i-1,i-W,0,.15);
    area+=face182(i-W-1,i-W,i)+face182(i-W-1,i,i-1);
   }
  }
  for(int i=W;i<N-W;i++){
   warp182[i]=tangent182(warp182[i],i);
   weft182[i]=tangent182(weft182[i],i);
   grad[i]=tangent182(grad[i],i);
   delta[i]=scale(tangent182(delta[i],i),.7/norm182[i]);
  }
  for(int sweep=0;sweep<3;sweep++){
   project182(W,N-W,1,grad,.35*area,.9);
   for(int r=1;r<H-1;r++)project182(r*W,r*W+W,1,weft182,.08*row182[r],.85);
   for(int c=0;c<W;c++)project182(W+c,N-W,W,warp182,col182[c],1);
  }
  for(int i=W;i<N-W;i++){
   V v=delta[i];double l=length(v);
   p[i]=add(p[i],scale(v,l>.001?.001/l:1));
  }
  // Retract onto each original yarn length after the tangent step.
  for(int c=0;c<W;c++){
   for(int k=0;k<=8;k++){
    double error=0,den=1e-10;
    V prev={0};
    for(int i=c+W;i<N;i+=W){
     V edge=sub(p[i],p[i-W]);
     double len=length(edge);
     error+=pitch179[side][i]-len;
     V n=scale(edge,1/(len+1e-12));
     if(i>=2*W){
      V g=tangent182(sub(prev,n),i-W);
      tmp[i-W]=g;den+=dot(g,g);
     }
     prev=n;
    }
    if(__builtin_fabs(error)<.00008)break;
    if(k==8){for(int i=c+W;i<N-W;i+=W)p[i]=old182[i];break;}
    for(int i=c+W;i<N-W;i+=W)p[i]=add(p[i],scale(tmp[i],clamp(.82*error/den,-.0004,.0004)));
   }
  }
 }
}
void coupled182(void){for(side=0;side<2;side++)solve182();}
