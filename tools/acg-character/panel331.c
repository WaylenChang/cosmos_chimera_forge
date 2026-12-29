// Two lining passes share the same moving outer wall and incident face order.
#include "fold330.c"
#define NF (MAX*3)
typedef struct {int i,j,k,sign;} Triangle;
static Triangle tri[NF];
static V outer[MAX],lining[MAX],pattern[MAX],guide[MAX],frame[MAX],reference[MAX],normal[NF];
static double gauge[MAX],scale[NF],warp[MAX],weft[MAX];
static int ends[MAX+1],cursor[MAX],ids[3*NF],mask[NF],active[MAX];
int panelLimit(void){return MAX;}
int faceLimit(void){return NF;}
void *panelBuffer(int key){
    switch(key){
        case 0:return outer;
        case 1:return lining;
        case 2:return pattern;
        case 3:return guide;
        case 4:return frame;
        case 5:return gauge;
        case 6:return tri;
        case 7:return normal;
        default:__builtin_trap();
    }
}
static V face(V *points,Triangle t){
    return cross(sub(points[t.j],points[t.i]),sub(points[t.k],points[t.i]));
}
static void topology(int n,int faces){
    for(int i=0;i<=n;i++)ends[i]=0;
    for(int f=0;f<faces;f++){
        Triangle t=tri[f];
        if((unsigned)t.i>=(unsigned)n||(unsigned)t.j>=(unsigned)n||
           (unsigned)t.k>=(unsigned)n||(t.sign!=1&&t.sign!=-1))__builtin_trap();
        ends[t.i+1]++;ends[t.j+1]++;ends[t.k+1]++;
        normal[f]=mul(unit(face(outer,t)),t.sign);
        scale[f]=1/(gauge[t.i]+gauge[t.j]+gauge[t.k]);
    }
    for(int i=0;i<n;i++){cursor[i]=ends[i];ends[i+1]+=ends[i];}
    for(int f=0;f<faces;f++){
        Triangle t=tri[f];
        ids[cursor[t.i]++]=f;ids[cursor[t.j]++]=f;ids[cursor[t.k]++]=f;
    }
}
static double zvalue(int f){
    Triangle t=tri[f];
    V a=sub(lining[t.i],outer[t.i]),b=sub(lining[t.j],outer[t.j]),c=sub(lining[t.k],outer[t.k]);
    return dot(normal[f],add(add(a,b),c))*scale[f];
}
static int flags(double z,double det){return (z<.5?1:0)|(z<0?2:0)|(det<0?4:0);}
static double errorAt(int i,int j){
    return dist(lining[i],lining[j])-dist(pattern[i],pattern[j]);
}
#ifdef EDGE393
#include "edges393.h"
#else
static void smooth(int n,int w,V *direction){
    for(int pass=0;pass<10;pass++)for(int k=w;k<n;k++){
        int i=pass%2?n-1-k+w:k;
        if(gauge[i]<1e-8)continue;
        V a=unit(sub(lining[i],outer[i])),d={0,0,0};
        int adjacent[]={i-w,i+w,i-1,i+1};
        for(int h=0;h<4;h++){
            int j=adjacent[h],side=j==i+1||j==i-1;
            if(j>=n||(side&&i/w!=j/w))continue;
            V e=sub(lining[j],lining[i]);
            double len=length(e);
            if(len<1e-9)continue;
            d=add(d,mul(e,(side?.12:.85)*(len-dist(pattern[j],pattern[i]))/len));
        }
        d=mul(add(d,mul(a,-dot(a,d))),.45);
        V adj=unit(add(mul(a,gauge[i]),d));
        if(dot(adj,direction[i])>.9)lining[i]=add(outer[i],mul(adj,gauge[i]));
    }
}
#endif
static void activate(int f){
    Triangle t=tri[f];
    active[t.i]=active[t.j]=active[t.k]=1;
}
static double loss(int i,int init,int repair,V *target,int *inverted){
    double cost=0;
    for(int r=ends[i];r<ends[i+1];r++){
        int f=ids[r];
        double z=zvalue(f),det=tri[f].sign*dot(normal[f],unit(face(lining,tri[f])));
        int m=flags(z,det);
        if(init){
            mask[f]=m;
            *inverted|=m&2;
            if(z<(repair?0:.65))*target=add(*target,mul(normal[f],(repair?.1:.65)-z));
        }else if(m&~mask[f])return INF;
        cost+=sq(max(0,.65-z))+sq(max(0,.12-det))+(m&1?1:0)+(m&2?2:0)+(m&4?5:0);
    }
    return cost;
}
static double span(int i,int a,int b){
    return dist(lining[i],lining[a])+dist(lining[i],lining[b]);
}
static double across(int i,int a,int b){
    return span(i,a,b)-dist(pattern[i],pattern[a])-dist(pattern[i],pattern[b]);
}
static void orient(int n,int w,int faces,int repair,V *direction){
    double warpBound=0,weftBound=0;
    if(repair){
        for(int i=0;i<w;i++)warp[i]=0;
        for(int i=0;i<n/w;i++)weft[i]=0;
        for(int i=w;i<n;i++)warp[i%w]+=errorAt(i,i-w);
        for(int i=1;i<n;i++)if(i%w)weft[i/w]+=errorAt(i,i-1);
        for(int i=0;i<w;i++)warpBound=max(warpBound,absd(warp[i]));
        for(int i=0;i<n/w;i++)weftBound=max(weftBound,absd(weft[i]));
    }
    for(int i=0;i<n;i++)active[i]=0;
    for(int f=0;f<faces;f++)if(zvalue(f)<(repair?0:.65))activate(f);
    for(int pass=0;pass<3;pass++)for(int r=0;r<n;r++){
        int i=pass%2?n-1-r:r;
        if(!active[i]||gauge[i]<1e-9)continue;
        V target={0,0,0};
        int inverted=0;
        double cost=loss(i,1,repair,&target,&inverted);
        if(cost<.001||dot(target,target)<1e-10)continue;
        target=unit(target);
        V old=lining[i],best=old,ray=unit(sub(old,outer[i]));
        int c=i%w,up=i<w?i:i-w,down=i+w<n?i+w:i,l=c?i-1:i,h=c<w-1?i+1:i;
        double prior=repair?span(i,up,down):0,width=repair?across(i,l,h):0;
        double delta=0,crossDelta=0;
        const double steps[]={.15,.35,.65,1};
        for(int k=0;k<4;k++){
            V trial=unit(add(ray,mul(sub(target,ray),steps[k])));
            if(repair?dot(trial,ray)<.5:dot(trial,direction[i])<(inverted?.30:.65))continue;
            lining[i]=add(mul(trial,gauge[i]),outer[i]);
            double next=loss(i,0,repair,&target,&inverted);
            if(next>=cost)continue;
            if(repair){
                double diff=span(i,up,down)-prior;
                if(absd(warp[c]+diff)>warpBound)continue;
                double change=across(i,l,h)-width;
                if(absd(weft[i/w]+change)>weftBound)continue;
                crossDelta=change;delta=diff;
            }
            cost=next;best=lining[i];
        }
        if(best.x!=old.x||best.y!=old.y||best.z!=old.z)
            for(int j=ends[i];j<ends[i+1];j++)activate(ids[j]);
        lining[i]=best;
        if(repair){warp[c]+=delta;weft[i/w]+=crossDelta;}
    }
}
static int valid(int i,int save){
    for(int r=ends[i];r<ends[i+1];r++){
        int f=ids[r];
        if(save&&mask[f]>=0)continue;
        int m=flags(zvalue(f),tri[f].sign*dot(normal[f],face(lining,tri[f])));
        if(save)mask[f]=m;
        else if(m&~mask[f])return 0;
    }
    return 1;
}
static void inner(int n,int w,int faces){
    for(int f=0;f<faces;f++)mask[f]=-1;
    for(int i=0;i<w;i++)warp[i]=0;
    for(int i=w;i<n;i++)warp[i%w]+=errorAt(i,i-w);
    for(int i=0;i<n;i++)reference[i]=unit(sub(lining[i],outer[i]));
    for(int pass=0;pass<6;pass++)for(int j=w;j<n;j++){
        int i=pass%2?n-1-j+w:j,c=i%w;
        double res=warp[c];
        if(gauge[i]<1e-8||absd(res)<1e-5)continue;
        int up=i-w,down=i+w<n?i+w:i,l=c?i-1:i,h=c<w-1?i+1:i;
        V old=lining[i],a=unit(sub(old,outer[i]));
        double e=errorAt(i,up),b=errorAt(i,down);
        double cost=res*res+.35*(e*e+b*b)+.5*(sq(errorAt(i,l))+sq(errorAt(i,h)));
        V step=add(unit(sub(old,lining[up])),unit(sub(old,lining[down])));
        step=add(step,mul(a,-dot(step,a)));
        step=mul(step,-res/(.12+dot(step,step)));
        if(dot(step,step)>gauge[i]*gauge[i]*.04)step=resize(step,.2*gauge[i]);
        valid(i,1);
        int ok=0;
        for(double amount=1;amount>.1;amount*=.5){
            V trial=unit(add(mul(a,gauge[i]),mul(step,amount)));
            if(dot(trial,reference[i])<.91)continue;
            lining[i]=add(mul(trial,gauge[i]),outer[i]);
            double a1=errorAt(i,up),b1=errorAt(i,down);
            double next=res+a1+b1-e-b;
            if(absd(next)>=absd(res)||next*next+.35*(a1*a1+b1*b1)+
                .5*(sq(errorAt(i,l))+sq(errorAt(i,h)))>=cost)continue;
            if(!valid(i,0))continue;
            for(int r=ends[i];r<ends[i+1];r++)mask[ids[r]]=-1;
            warp[c]=next;ok=1;break;
        }
        if(!ok)lining[i]=old;
    }
}
void panel(int n,int w,int faces){
    if(n<1||n>MAX||w<1||n%w||faces<0||faces>NF)__builtin_trap();
    topology(n,faces);
#ifdef EDGE393
    measure393(n,w);
#endif
    for(int pass=0;pass<2;pass++){
        V *direction=pass?frame:guide;
        if(pass)for(int i=0;i<n;i++)frame[i]=unit(sub(lining[i],outer[i]));
        smooth(n,w,direction);
        orient(n,w,faces,0,direction);
        inner(n,w,faces);
        orient(n,w,faces,1,direction);
    }
}
