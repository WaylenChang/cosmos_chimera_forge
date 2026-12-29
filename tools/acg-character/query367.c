#include "chest104.c"

// The node already contains every face bound plus 1e-9 padding. Expand
// that enclosure by the exact point tolerance from the per-face predicate.
// Keep NaN comparisons conservative for rays parallel to a slab.
static unsigned visited367,rejected367;
static double nearest367(int i,double d){
 const Box *p=boxes+i;
 visited367++;
 if(point.x<p->lo.x-.046||point.x>p->hi.x+.046||
    point.y<p->lo.y-.046||point.y>p->hi.y+.046||
    point.z<p->lo.z-.046||point.z>p->hi.z+.046){
  rejected367++;
  return d;
 }
 V a=sub(p->lo,origin),b=sub(p->hi,origin);
 double x=a.x*inv.x,y=a.y*inv.y,z=a.z*inv.z;
 double u=b.x*inv.x,v=b.y*inv.y,w=b.z*inv.z;
 if(max(0,max(min(x,u),max(min(y,v),min(z,w))))>
    min(d+1e-9,min(max(x,u),min(max(y,v),max(z,w)))))return d;
 if(p->left)return nearest367(p->right,nearest367(p->left,d));
 for(int j=p->first;j<p->end;j++){
  const Face *f=faces+j;
  if(skip&&f->sleeve)continue;
  V e=sub(f->b,f->a),h=sub(f->c,f->a),normal=cross(e,h);
  double det=dot(dir,normal),s=det>0?1:-1;
  if(det==0)continue;
  V t=sub(origin,f->a);
  double m=s*dot(dir,cross(t,h));
  if(m<0)continue;
  double n=s*dot(dir,cross(e,t));
  if(n<0||m+n>abs(det))continue;
  double k=-s*dot(t,normal);
  if(k<0)continue;
  V lo=sub(low(f->a,low(f->b,f->c)),pad),hi=sub(high(f->a,high(f->b,f->c)),(V){-.046,-.046,-.046});
  if(point.x<lo.x||point.y<lo.y||point.z<lo.z||point.x>hi.x||point.y>hi.y||point.z>hi.z)continue;
  double r=k/abs(det);
  V delta=sub(origin,(V){dir.x*r+origin.x,dir.y*r+origin.y,dir.z*r+origin.z});
  d=min(d,__builtin_sqrt(dot(delta,delta)));
 }
 return d;
}
double query367(double x,double y,double z,double a,double b,double c,double u,double v,double w,int omit,double d){
 point=(V){x,y,z};origin=(V){a,b,c};dir=(V){u,v,w};inv=(V){1/u,1/v,1/w};skip=omit;
 return nearest367(0,d);
}
unsigned counts367(int rejected){return rejected?rejected367:visited367;}
