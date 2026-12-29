// Match Vector3.applyMatrix4 and SkinnedMesh.boneTransform including the
// perspective divide for each individual term. Never fold bind into world.
#define LIMIT 262144
#define BONES 1024
typedef struct {double x,y,z;} Point396;
static float positions[LIMIT][3],weights[LIMIT][4];
static unsigned joints[LIMIT][4],samples[LIMIT];
static double matrices[BONES+3][16];
static Point396 output[LIMIT];
#ifdef HIP397
static Point396 local397[LIMIT];
static unsigned stamp397[LIMIT],hits397;
static float field397[80*52];
static double map397[16];
static void splat397(Point396 p);
unsigned shared397(void){return hits397;}
#endif
void *stream396(unsigned k){
 switch(k){
  case 0:return positions;
  case 1:return weights;
  case 2:return joints;
  case 3:return samples;
  case 4:return matrices;
  case 5:return output;
#ifdef HIP397
  case 6:return field397;
  case 7:return map397;
#endif
  default:__builtin_trap();
 }
}
static Point396 transform396(Point396 v,const double *e){
 double x=v.x,y=v.y,z=v.z,w=1/(e[3]*x+e[7]*y+e[11]*z+e[15]);
 return (Point396){(e[0]*x+e[4]*y+e[8]*z+e[12])*w,
                   (e[1]*x+e[5]*y+e[9]*z+e[13])*w,
                   (e[2]*x+e[6]*y+e[10]*z+e[14])*w};
}
void skin396(unsigned n,unsigned count,unsigned bones,int indexed,unsigned offset
#ifdef HIP397
 ,unsigned epoch,int hip
#endif
 ){
#ifdef HIP397
 hits397=0;
#endif
 if(offset>LIMIT||n>LIMIT-offset||count>LIMIT||bones>BONES||(!indexed&&n!=count))__builtin_trap();
 for(unsigned h=0;h<count;h++){
  unsigned i=indexed?samples[h]:h;
  if(i>=n)__builtin_trap();
#ifdef HIP397
  if(!hip&&epoch&&stamp397[i]==epoch){
   output[h]=transform396(local397[i],matrices[2]);hits397++;continue;
  }
#endif
  const float *src=positions[i];
  Point396 p=transform396((Point396){src[0],src[1],src[2]},matrices[0]),q={0,0,0};
  for(int j=0;j<4;j++){
   double w=weights[offset+i][j];
   if(!w)continue;
   unsigned id=joints[offset+i][j];
   if(id>=bones)__builtin_trap();
   Point396 v=transform396(p,matrices[3+id]);
   q.x+=v.x*w;q.y+=v.y*w;q.z+=v.z*w;
  }
  Point396 local=transform396(q,matrices[1]);
#ifdef HIP397
  if(hip){
   local397[i]=local;stamp397[i]=epoch;
   splat397(transform396(local,map397));continue;
  }
#endif
  output[h]=transform396(local,matrices[2]);
 }
}
