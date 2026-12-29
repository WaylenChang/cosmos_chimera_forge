#include "batch101.c"

// The body solve owns its own memory range. Vertex consumers read only
// after the worker publishes the complete axial, limb and hip passes.
typedef struct {double id,a,t,sign,bones,params,ids[4],weights[4];} Fold;
static V readPoint(float *p,int i){return (V){p[3*i],p[3*i+1],p[3*i+2]};}
static void writePoint(float *p,int i,V v){p[3*i]=v.x;p[3*i+1]=v.y;p[3*i+2]=v.z;}
int body103(double *data,int *args){
 int n=args[0],count=args[1],offset=args[2],axilla=args[3],total=args[4];
 float *p=(float*)(data+args[5]),*out=(float*)(data+args[6]);
 double *indices=data+args[7];
 Fold *fold=(Fold*)(data+offset);
 Joint *joints=(Joint*)data;
 for(int i=0;i<axilla;i++){
  int j=fold[i].id;writePoint(out,j,readPoint(p,j));
 }
 for(int i=0;i<n;i++){
  Joint *v=joints+i;
  Band *b=(Band*)(data+(int)v->band);
  v->point=b->leg&&abs(v->u)<=.104?readPoint(out,indices[i]):v->rest;
 }
 bend(data,0,n);
 for(int i=0;i<n;i++)writePoint(out,indices[i],joints[i].point);
 for(int i=0;i<total;i++){
  Fold *f=fold+i;
  int j=f->id,arm=i<axilla;
  double *args=data+(int)f->params,gain=args[0];
  V v=readPoint(arm?out:p,j);
  if(gain>0){
   Group g;
   g.bones=f->bones;g.bind=count;
   for(int k=0;k<4;k++){g.id[k]=f->ids[k];g.weight[k]=f->weights[k];}
   if(!prepare(&g,data))return 0;
   if(arm){
    v=transform(v,g.m);
    double x=v.x*f->sign,zone=smooth((.14-abs(v.z))/.09);
    v.x+=f->sign*gain*f->t*zone*(f->a*.026*smooth((.188-x)/.073)-(1-f->a)*.013*smooth((x-.064)/.055));
    v=transform(v,g.inverse);
   }else{
    V pivot={args[1],args[2],args[3]};
    Q turn={args[4],args[5],args[6],args[7]};
    V target=add(rotate(diff(v,pivot),interp(turn,f->t)),pivot,1);
    v=lerp(v,transform(target,g.inverse),f->a*gain);
   }
  }
  writePoint(out,j,v);
 }
 return 1;
}
