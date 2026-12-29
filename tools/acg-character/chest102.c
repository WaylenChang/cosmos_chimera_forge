#include "hierarchy101.c"

// Shared arena offsets are byte addresses. Only the projector writes UV and
// face streams. The ray hierarchy and seat raster have disjoint outputs.
typedef struct {double *mat;float *pos,*w;unsigned *ids,*idx;int n;Sample *points;int sleeve;} Mesh;
int project102(Mesh *jobs,int n,Face *dst,V *uv){
 int count=0;
 for(int i=0;i<n;i++){
  Mesh m=jobs[i];
  count=pack(dst,uv,count,m.mat,m.pos,m.w,m.ids,m.idx,m.n,m.points,m.sleeve);
 }
 return count;
}
void bind102(Face *src){faces=src;}
