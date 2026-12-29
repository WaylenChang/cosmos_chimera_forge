#pragma once
// Release 326 unfold320. Trial rays come from the same JS trigonometry.
#include "finish339.c"
static V directions347[64];
V *rays347(void){return directions347;}
typedef struct {
    V *p;
    double u[MAX],v[MAX],warp,width,stretch,du,dv;
} Path347;
static Path347 paths347[2];

static int flags347(int f){
    Triangle t=tri[f];
    V a=mul(face(outer,t),t.sign),b=mul(face(lining,t),t.sign);
    V d=add(add(sub(lining[t.i],outer[t.i]),sub(lining[t.j],outer[t.j])),sub(lining[t.k],outer[t.k]));
    return (dot(a,d)<0?1:0)|(dot(a,b)<0?2:0);
}
static void init347(Path347 *s,V *p,V *q,int w,int n){
    s->p=p;s->warp=s->width=s->stretch=0;
    for(int i=0;i<w;i++)s->u[i]=0;
    for(int i=0;i<n/w;i++)s->v[i]=0;
    for(int i=w;i<n;i++){
        s->u[i%w]+=dist(p[i],p[i-w])-dist(q[i],q[i-w]);
        if(i%w)s->v[i/w]+=dist(p[i],p[i-1])-dist(q[i],q[i-1]);
    }
    for(int i=0;i<w;i++)s->warp=max(s->warp,__builtin_fabs(s->u[i]));
    for(int i=0;i<n/w;i++){
        s->width=max(s->width,__builtin_fabs(s->v[i]));
        s->stretch=max(s->stretch,s->v[i]);
    }
}
static double vertical347(V *p,int i,int w,int n){
    return dist(p[i],p[i-w])+(i+w<n?dist(p[i],p[i+w]):0);
}
static double horizontal347(V *p,int i,int c,int w){
    return (c?dist(p[i],p[i-1]):0)+(c<w-1?dist(p[i],p[i+1]):0);
}
int unfold347(int n,int w,int faces){
    if(n<1||n>MAX||w<1||n%w||faces<0||faces>NF)__builtin_trap();
    topology(n,faces);
    int any=0,changed=0;
    for(int f=0;f<faces;f++)any|=mask[f]=flags347(f);
    if(!any)return 0;
    init347(paths347,outer,cut339,w,n);
    init347(paths347+1,lining,pattern,w,n);
    for(int pass=0;pass<3;pass++)for(int j=w;j<n;j++){
        int i=pass%2?n-1-j+w:j,c=i%w,r=i/w;
        if(!gauge[i])continue;
        int bad=0;
        for(int h=ends[i];h<ends[i+1];h++)bad|=mask[ids[h]];
        if(!bad)continue;
        V X=outer[i],Y=lining[i];
        for(int l=0;l<2;l++){
            Path347 *t=paths347+l;
            t->du=t->u[c]-vertical347(t->p,i,w,n);
            t->dv=t->v[r]-horizontal347(t->p,i,c,w);
        }
        int accepted=0,multi=c&&c<w-1&&i+w<n;
        for(int p=multi?0:1;p<(multi?3:2)&&!accepted;p++){
            double pivot=p==0?.5:p==1?0:1;
            V base=add(X,mul(sub(Y,X),pivot));
            for(int k=0;k<64;k++){
                V ray=mul(directions347[k],gauge[i]);
                outer[i]=add(base,mul(ray,-pivot));
                lining[i]=add(outer[i],ray);
                int ok=1,gain=0;
                double u[2],v[2];
                for(int l=0;l<2;l++){
                    Path347 *t=paths347+l;
                    u[l]=t->du+vertical347(t->p,i,w,n);
                    v[l]=t->dv+horizontal347(t->p,i,c,w);
                    if(__builtin_fabs(u[l])>t->warp+.00001||__builtin_fabs(v[l])>t->width+.00001||v[l]>t->stretch+.00001){ok=0;break;}
                }
                if(!ok)continue;
                for(int h=ends[i];h<ends[i+1];h++){
                    int f=ids[h],m=flags347(f);
                    if(m&~mask[f]){ok=0;break;}
                    gain|=m!=mask[f];
                }
                if(!ok||!gain)continue;
                for(int l=0;l<2;l++){
                    paths347[l].u[c]=u[l];paths347[l].v[r]=v[l];
                }
                // Only this vertex moved, so only its incident masks changed.
                for(int h=ends[i];h<ends[i+1];h++)mask[ids[h]]=flags347(ids[h]);
                accepted=changed=1;break;
            }
        }
        if(!accepted){outer[i]=X;lining[i]=Y;}
    }
    return changed;
}
