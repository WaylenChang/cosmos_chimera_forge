#include "pack99.c"

// Refit fixed-width leaves in linear order. For finite chest coordinates,
// comparison bounds preserve the padded slab predicate including signed zero.
static V lower101(V a,V b){return (V){a.x<b.x?a.x:b.x,a.y<b.y?a.y:b.y,a.z<b.z?a.z:b.z};}
static V upper101(V a,V b){return (V){a.x>b.x?a.x:b.x,a.y>b.y?a.y:b.y,a.z>b.z?a.z:b.z};}
void refit101(Face *src,int n){
 faces=src;
 int leaves=(n+15)/16;
 if(!leaves)leaves=1;
 int first=leaves-1;
 // A heap with exactly 'leaves' leaves is not naturally left-to-right.
 // Rotate the bottom level so depth-first traversal preserves face order.
 int width=1;while(width<leaves)width*=2;
 for(int l=0;l<leaves;l++){
  int index=width-1+l;
  if(index>=2*leaves-1)index-=leaves;
  Box *p=boxes+index;
  p->left=0;p->first=l*16;p->end=n<p->first+16?n:p->first+16;
  V lo={1e300,1e300,1e300},hi={-1e300,-1e300,-1e300};
  for(int i=p->first;i<p->end;i++){
   Face *f=src+i;
   lo=lower101(lo,lower101(f->a,lower101(f->b,f->c)));
   hi=upper101(hi,upper101(f->a,upper101(f->b,f->c)));
  }
  p->lo=sub(lo,(V){1e-9,1e-9,1e-9});
  p->hi=sub(hi,(V){-1e-9,-1e-9,-1e-9});
 }
 for(int i=first-1;i>=0;i--){
  Box *p=boxes+i,*a=boxes+2*i+1,*b=a+1;
  p->left=2*i+1;p->right=2*i+2;
  p->lo=lower101(a->lo,b->lo);p->hi=upper101(a->hi,b->hi);
 }
}
