// Current material frame batch. Preserve all four homogeneous rows,
// multiply in the original order and retain both determinant evaluations.
#include "trim353.c"
typedef struct {double e[16];} Mat354;
typedef struct {Mat354 forward; double inverse[9];} Frame354;
static Mat354 bones354[1024],bind354[3];
static double weights354[4096][8];
static Frame354 frames354[4096];

void *data354(int key){
    switch(key){
        case 0:return bones354;
        case 1:return bind354;
        case 2:return weights354;
        case 3:return frames354;
        default:__builtin_trap();
    }
}
static void product354(double *dst,const double *a,const double *b){
    for(int j=0;j<16;j+=4)for(int k=0;k<4;k++)
        dst[j+k]=a[k]*b[j]+a[k+4]*b[j+1]+a[k+8]*b[j+2]+a[k+12]*b[j+3];
}
static int framesForPose354(int count,int bones,int waist){
    if(count<1||count>4096||bones<1||bones>1024)__builtin_trap();
    for(int h=0;h<count;h++){
        double *input=weights354[h],blend[16]={0},left[16],right[16];
        for(int j=0;j<4;j++){
            double w=input[j+4];
            if(!w)continue;
            int id=(int)input[j];
            if((unsigned)id>=(unsigned)bones)__builtin_trap();
            for(int k=0;k<16;k++)blend[k]+=w*bones354[id].e[k];
        }
        double *m=frames354[h].forward.e,*r=frames354[h].inverse;
        if(waist){
            // Waist premultiplies the blend by the combined outer transform.
            product354(left,bind354[1].e,blend);
            product354(m,left,bind354[0].e);
        }else{
            product354(left,blend,bind354[0].e);
            product354(right,bind354[1].e,left);
            product354(m,bind354[2].e,right);
        }
        double a=m[0],b=m[1],c=m[2],d=m[4],e=m[5],f=m[6],g=m[8],i=m[9],j=m[10];
        if(absd(a*e*j-a*f*i-b*d*j+b*f*g+c*d*i-c*e*g)<1e-9)return 0;
        double u=j*e-f*i,v=f*g-j*d,w=i*d-e*g,det=a*u+b*v+c*w;
        if(det==0){for(int k=0;k<9;k++)r[k]=0;continue;}
        double s=1/det;
        r[0]=u*s;r[1]=(c*i-j*b)*s;r[2]=(f*b-c*e)*s;
        r[3]=v*s;r[4]=(j*a-c*g)*s;r[5]=(c*d-f*a)*s;
        r[6]=w*s;r[7]=(b*g-i*a)*s;r[8]=(e*a-b*d)*s;
    }
    return 1;
}

int material354(int count,int bones){return framesForPose354(count,bones,0);}

int frames357(int count,int bones){return framesForPose354(count,bones,1);}
