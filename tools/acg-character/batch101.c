#include "batch98.c"

// Fixed record layout shared with the JS writer. A group belongs to exactly
// one worker. No inverse is shared across poses.
typedef struct {double bones,bind,id[4],weight[4],m[16],inverse[16];} Group;
static int prepare(Group *group,double *data){
 double *bones=data+(int)group->bones,*bind=data+(int)group->bind;
 double blend[16]={0};
 for(int j=0;j<4;j++){
  double w=group->weight[j];
  if(w==0)continue;
  double *matrix=bones+16*(int)group->id[j];
  for(int i=0;i<16;i++)blend[i]+=w*matrix[i];
 }
 double *m=group->m;
 for(int col=0;col<16;col+=4)for(int row=0;row<4;row++)
  m[col+row]=blend[row]*bind[col]+blend[row+4]*bind[col+1]+blend[row+8]*bind[col+2]+blend[row+12]*bind[col+3];
 // The host routes non-affine binds and bones through the original path.
 double a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],h=m[9],i=m[10],x=m[12],y=m[13],z=m[14],w=m[15];
 double A=-h*f*w+e*i*w,B=g*f*w-d*i*w,C=-g*e*w+d*h*w;
 double det=a*A+b*B+c*C;
 if(abs(det)<1e-9||m[3]||m[7]||m[11])return 0;
 double k=1/det;
 double *r=group->inverse;
 r[0]=A*k;r[1]=(h*c*w-b*i*w)*k;r[2]=(-e*c*w+b*f*w)*k;r[3]=0;
 r[4]=B*k;r[5]=(-g*c*w+a*i*w)*k;r[6]=(d*c*w-a*f*w)*k;r[7]=0;
 r[8]=C*k;r[9]=(g*b*w-a*h*w)*k;r[10]=(-d*b*w+a*e*w)*k;r[11]=0;
 r[12]=(x*h*f-g*y*f-x*e*i+d*y*i+g*e*z-d*h*z)*k;
 r[13]=(g*y*c-x*h*c+x*b*i-a*y*i-g*b*z+a*h*z)*k;
 r[14]=(x*e*c-d*y*c-x*b*f+a*y*f+d*b*z-a*e*z)*k;
 r[15]=(d*h*c-g*e*c+g*b*f-a*h*f-d*b*i+a*e*i)*k;
 return 1;
}
void dispatch(double *data,int mode,int begin,int end){
 if(mode!=101){work(data,mode,begin,end);return;}
 Group *list=(Group*)(data+1048576);
 for(int i=begin;i<end;i++)if(!prepare(list+i,data))data[1048574+(begin!=0)]=1;
}

// Visit edges in authored order. For positive metre-scale limits a squared
// distance strictly below the rounded square is safely slack. Test equality
// and all longer edges with the original square root and comparison.
typedef struct {unsigned i,j;double x,y,limit,squared;} Link;
void relax101(V *p,Link *links,int *lengths){
 for(int g=0;g<4;g++){
  int n=lengths[g];
  for(int pass=0;pass<6;pass++){
   for(int i=0;i<n;i++){
    Link *e=links+(pass%2?i:n-1-i);
    V *u=p+e->i,*v=p+e->j,d=diff(*v,*u);
    double squared=dot(d,d);
    if(squared<e->squared)continue;
    double r=sqrt(squared);
    if(r<=e->limit)continue;
    double t=.72*(r-e->limit)/r;
    d=(V){d.x*t,d.y*t,d.z*t};
    *u=add(*u,d,e->x);*v=add(*v,d,-e->y);
   }
   for(int row=0;row<=40;row+=40)for(int c=10;c<52;c++){
    int i=row*57+c;
    p[i+2337]=p[i]=lerp(p[i],p[i+2337],.5);
   }
  }
  links+=n;
 }
}
