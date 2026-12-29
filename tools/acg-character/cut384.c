#ifndef PREFIX387
#include "recover372.c"
#endif

static double grid384[512][6], inv384[4096][9], uv384[4096][5], slip384[4096][3];
static float xyz384[4096][3];
void *cut384(int i){
    switch(i){
        case 0:return grid384;
        case 1:return inv384;
        case 2:return uv384;
        case 3:return slip384;
        case 4:return xyz384;
        default:__builtin_trap();
    }
}

void write384(int n,int cols,int closed){
    if(n<1||n>4096||cols<1||cols>512)__builtin_trap();
    for(int i=0;i<n;i++){
        double *uv=uv384[i],a=uv[2],b=uv[3],d[3];
        int k=uv[0],l=uv[1],r=uv[4];
        if((unsigned)k>=512-cols||(unsigned)l>=512-cols||(unsigned)r>=4096)__builtin_trap();
        for(int j=0;j<(closed?6:3);j++){
            double x=grid384[k][j],y=grid384[k+cols][j];
            x+=(grid384[l][j]-x)*a;
            y+=(grid384[l+cols][j]-y)*a;
            double v=x+(y-x)*b;
            if(j<3)d[j]=v;
            else slip384[i][j-3]=v;
        }
        double *m=inv384[r];
        for(int j=0;j<3;j++){
            double v=m[j]*d[0]+m[j+3]*d[1]+m[j+6]*d[2];
            xyz384[i][j]=(double)xyz384[i][j]+v;
        }
    }
}
