#include "physics97.c"

__attribute__((import_module("env"),import_name("angle"))) double angle(double,double);
__attribute__((import_module("env"),import_name("hypot2"))) double hypot2(double,double);

// Stream one garment into the two consumers without materializing JS faces.
// Inputs are the live position buffer, weights, indices and current matrices.
typedef struct {V xyz,chart;} Sample;
int pack(Face *dst,V *uv,int count,double *mat,float *pos,float *weights,
         unsigned *ids,unsigned *idx,int n,Sample *points,int sleeve){
 for(int i=0;i<n;i++){
  int k=idx[i];
  V p=transform((V){pos[k*3],pos[k*3+1],pos[k*3+2]},mat),q={0,0,0};
  for(int j=k*4;j<k*4+4;j++){
   double w=weights[j];if(!w)continue;
   V b=transform(p,mat+64+16*ids[j]);
   q.x+=b.x*w;q.y+=b.y*w;q.z+=b.z*w;
  }
  q=transform(transform(transform(q,mat+16),mat+32),mat+48);
  double y=q.y-1.25,z=q.z,sign=z>0?1:z<0?-1:z;
  double a=y>0?angle(z,y):sign*3.141592653589793/2;
  points[k]=(Sample){q,{180+q.x/.0015,340+(a*.15-sign*min(0,y))/.0015,hypot2(z,max(0,y))}};
 }
 int length=idx[n++];
 for(int i=0;i<length;i++){
  int a=idx[n++],b=idx[n++],c=idx[n++];
  double x=abs(points[a].xyz.x);
  if(x<.009||x>.257)continue;
  dst[count]=(Face){points[a].xyz,points[b].xyz,points[c].xyz,sleeve};
  uv[3*count]=points[a].chart;uv[3*count+1]=points[b].chart;uv[3*count+2]=points[c].chart;
  count++;
 }
 return count;
}
