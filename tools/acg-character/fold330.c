// Strict binary64 translation of Release 326 fold212. Trigonometry stays in JS.
#include "strip329.c"
#define W 57
#define H 64
#define INF __builtin_inf()
#define absd __builtin_fabs
static V p[W*H],cut[W*H],u[W*H];
static double g[W*H],angles[20];
static const int ring[]={-W,1,W+1,W,-1,-W-1,-W};
static V cross(V a,V b){
    return (V){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};
}
static double area(V *v,int i,int j,int k){
    return length(cross(sub(v[j],v[i]),sub(v[k],v[i])));
}
static double sq(double x){return x*x;}
static double min(double a,double b){return a<b?a:b;}
static double max(double a,double b){return a>b?a:b;}
static double dist(V a,V b){return length(sub(a,b));}
static V rotate(V v,V r,double w){
    double a=w*v.x+r.y*v.z-r.z*v.y;
    double b=w*v.y+r.z*v.x-r.x*v.z;
    double c=w*v.z+r.x*v.y-r.y*v.x;
    double d=-r.x*v.x-r.y*v.y-r.z*v.z;
    return (V){a*w+d*-r.x+b*-r.z-c*-r.y,
               b*w+d*-r.y+c*-r.x-a*-r.z,
               c*w+d*-r.z+a*-r.y-b*-r.x};
}
static int sharp(int i,int lo,int hi){
    V normals[6];
    for(int k=lo;k<hi;k++){
        normals[k]=unit(cross(sub(p[i+ring[k]],p[i]),sub(p[i+ring[k+1]],p[i])));
        if(k>lo&&dot(normals[k-1],normals[k])<-.2)return 1;
    }
    return hi-lo==6&&dot(normals[5],normals[0])<-.2;
}
typedef struct {
    double reserve[12],rest[6],local;
    int stressed;
} Fan;
static double energy(int i,int lo,int hi,int paired,double sign,int reference,Fan *f){
    V normals[6];
    double cost=0;
    f->local=0;
    f->stressed=0;
    for(int k=lo;k<hi;k++){
        int j=i+ring[k],l=i+ring[k+1];
        V a=sub(p[j],p[i]),b=sub(p[l],p[i]),m=cross(a,b);
        double size=length(m);
        if(size<1e-12)return INF;
        f->local+=size;
        normals[k]=m=mul(m,1/size);
        double gap=sign*(dot(m,u[i])*g[i]+dot(m,u[j])*g[j]+dot(m,u[l])*g[l])/(g[i]+g[j]+g[l]);
        a=add(add(a,mul(u[j],g[j])),mul(u[i],-g[i]));
        b=add(add(b,mul(u[l],g[l])),mul(u[i],-g[i]));
        double jac=dot(cross(a,b),m)/size;
        if(reference){
            if(paired){
                f->reserve[k]=gap<0?gap:gap<.5?min(.002,gap):min(.501,gap);
                f->reserve[k+6]=min(.002,jac);
            }else{
                f->reserve[k]=gap>=.4999?min(.51,gap):gap>=-.0001?min(.005,gap):gap;
                f->reserve[k+6]=min(.015,jac);
            }
            f->rest[k]=area(cut,i,j,l);
        }else if(gap<f->reserve[k]-1e-10||jac<f->reserve[k+6]-1e-10)return INF;
        if(paired){
            if(gap<.5||jac<0)f->stressed=1;
            cost+=(gap<.5?.12:0)+(gap<0?1:0)+(jac<0?2:0);
        }
        cost+=sq(max(0,.65-gap))+sq(max(0,.15-jac));
        cost+=.1*sq((size-f->rest[k])/(f->rest[k]+1e-10));
    }
    for(int k=lo;k<(hi-lo==6?6:hi-1);k++)
        cost+=sq(max(0,.4-dot(normals[k],normals[(k+1)%6])));
    return cost;
}
void *layout(int key){
    switch(key){
        case 0:return p;
        case 1:return cut;
        case 2:return u;
        case 3:return g;
        case 4:return angles;
        default:__builtin_trap();
    }
}
int foldCapacity(void){return W*H;}
void fold(int n,double sign,int passes,int paired,int tension){
    if(n>W*H||n<W||n%W)__builtin_trap();
    double error[H],limit[H],residual=0;
    for(int j=0;j<n/W;j++)error[j]=0;
    for(int i=1;i<n;i++)if(i%W)error[i/W]+=dist(p[i],p[i-1])-dist(cut[i],cut[i-1]);
    for(int j=0;j<n/W;j++)limit[j]=error[j];
    for(int i=W+1;i<n;i++)if(i%W){
        residual+=area(p,i-W-1,i-W,i)-area(cut,i-W-1,i-W,i);
        residual+=area(p,i-W-1,i-1,i)-area(cut,i-W-1,i-1,i);
    }
    const double bound=absd(residual);
    for(int pass=0;pass<passes;pass++)for(int v=W;v<n-W;v++){
        int i=pass%2?n-1-v:v,r=i/W;
        int lo=i%W==W-1?3:0,hi=i%W==0?3:6;
        int l=i%W==0?i:i-1,h=i%W==W-1?i:i+1;
        if(tension&&(l==i||h==i||absd(error[r])<.00008))continue;
        if(!paired&&!sharp(i,lo,hi))continue;
        V x=p[i],best=x;
        double L=dist(cut[i],cut[l]),R=dist(cut[i],cut[h]);
        double l0=dist(x,p[l])-L,r0=dist(x,p[h])-R;
        if(tension&&absd(l0)<.15*L&&absd(r0)<.15*R)continue;
        Fan fan;
        double cost=energy(i,lo,hi,paired,sign,1,&fan);
        if((paired&&!fan.stressed&&!tension)||!__builtin_isfinite(cost))continue;
        V axis=unit(sub(p[i+W],p[i-W]));
        if(dot(axis,axis)<.9)continue;
        double initial=fan.local,width=dist(x,p[l])+dist(x,p[h]);
        double used=0,areaUsed=0,local0=l0*l0+r0*r0;
        if(tension)cost+=1e6*(local0+sq(error[r])/(W-1));
        for(int k=0;k<20;k+=2){
            p[i]=add(rotate(sub(x,p[i-W]),mul(axis,angles[k]),angles[k+1]),p[i-W]);
            double dw=dist(p[i],p[l])+dist(p[i],p[h])-width;
            double e=error[r]+dw;
            if(absd(dw)>.00045||e*limit[r]<0||absd(e)>absd(limit[r]))continue;
            double next=energy(i,lo,hi,paired,sign,0,&fan)+dw*dw*1e6;
            if(tension){
                double a=dist(p[i],p[l])-L,b=dist(p[i],p[h])-R;
                double strain=a*a+b*b;
                if(strain>=local0||absd(e)>=absd(error[r]))continue;
                if(max(absd(a),absd(b))>max(absd(l0),absd(r0)))continue;
                next+=1e6*(strain+e*e/(W-1));
            }
            double delta=fan.local-initial;
            if(next<cost&&absd(residual+delta)<=bound){
                cost=next;best=p[i];used=dw;areaUsed=delta;
            }
        }
        p[i]=best;error[r]+=used;residual+=areaUsed;
    }
}
