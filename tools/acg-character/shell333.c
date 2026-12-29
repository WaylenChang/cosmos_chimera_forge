// Synchronous sleeve wall director search, preserving Release 326 trial order.
#include "rings332.c"
typedef struct {V position,direction,original;double gauge;} Sample;
typedef struct {V normal,slope;double gap,area,minGap,minArea;} Wall;
typedef struct {V axis;double level;} Guard;
typedef struct {
    Wall star[6];
    int count,finish,changed;
    double cost,bound;
    V x,original,best;
} Search;
static Sample samples[2][W*H];
static double trig[24];
static int inward[2];
Sample *sleeve(int faceIndex){
    if(faceIndex<0||faceIndex>1)__builtin_trap();
    return samples[faceIndex];
}
double *circle(void){return trig;}
static double wallCost(double gap,double a,int finish){
    double v=sq(max(0,.64-gap))+2*sq(max(0,.18-a));
    return finish?v+(gap<.5?.045:0)+(gap<0?1:0)+(a<0?1:0):v;
}
static double floor333(double x,double threshold){
    if(x<0)return x;
    return x<threshold?min(x,.002):min(x,threshold+.001);
}
static void evaluate(Search *s,V v){
    if(dot(v,s->original)<s->bound)return;
    V m=sub(v,s->x);
    double next=0;
    for(int k=0;k<s->count;k++){
        Wall *w=s->star+k;
        double gap=w->gap+dot(w->normal,m),a=w->area+dot(w->slope,m);
        if(gap<w->minGap||a<w->minArea)return;
        next+=wallCost(gap,a,s->finish);
        if(next>=s->cost)return;
    }
    if(next<s->cost-1e-10){
        s->cost=next;
        s->best=v;
        s->changed=1;
    }
}
static void plane(Guard *guards,int *count,V axis,double value){
    double size=length(axis);
    if(size<1e-12||absd(value)>size)return;
    guards[(*count)++]=(Guard){mul(axis,1/size),value/size};
}
static void improve(Search *s){
    Guard guards[31];
    int count=0;
    plane(guards,&count,s->original,s->bound+1e-8);
    for(int k=0;k<s->count;k++){
        Wall *a=s->star+k;
        double z=dot(a->normal,s->x)-a->gap,h=dot(a->slope,s->x)-a->area;
        plane(guards,&count,a->normal,z+floor333(a->gap,.5)+1e-7);
        plane(guards,&count,a->slope,h+floor333(a->area,0)+1e-7);
        if(a->gap<.5)plane(guards,&count,a->normal,z+.501);
        if(a->gap<0)plane(guards,&count,a->normal,z+.001);
        if(a->area<0)plane(guards,&count,a->slope,h+.001);
    }
    for(int j=0;j<count;j++){
        V axis=guards[j].axis;
        double l=guards[j].level;
        V a=add(s->x,mul(axis,-dot(s->x,axis)));
        if(dot(a,a)>1e-16)
            evaluate(s,unit(add(resize(a,__builtin_sqrt(max(0,1-l*l))),mul(axis,l))));
        for(int k=0;k<j;k++){
            V d=guards[k].axis;
            double t=guards[k].level,cosine=dot(axis,d),det=1-cosine*cosine;
            if(det<1e-10)continue;
            a=add(mul(axis,(l-cosine*t)/det),mul(d,(t-cosine*l)/det));
            double r=1-dot(a,a);
            if(r<0)continue;
            V b=mul(cross(axis,d),__builtin_sqrt(r/det));
            evaluate(s,unit(add(a,b)));
            evaluate(s,unit(sub(a,b)));
        }
    }
}
#ifdef LOCAL390
#include "local390.h"
#endif
static void update333(int i,int first,int shared,double bound,int finish,int exact){
#ifdef LOCAL390
    if(!pending390[first][i]){skips390++;return;}
    pending390[first][i]=0;
#endif
    Search search;
    search.cost=0;search.count=0;search.changed=0;
    search.bound=bound;search.finish=finish;
    int active=0;
    for(int f=first;f<=(shared?1:first);f++){
        Sample *p=samples[f],x=p[i];
        for(int k=0;k<6;k++){
            if(shared&&(i<W?(k<1||k>3):(k>=1&&k<=3)))continue;
            if((i%W==0&&k>=3)||(i%W==W-1&&k<3))continue;
            Sample j=p[i+ring[k]],l=p[i+ring[k+1]];
            Wall *s=search.star+search.count++;
            V e=sub(j.position,x.position),h=sub(l.position,x.position);
            V norm=cross(e,h);
            double size=length(norm);
            if(size<1e-12)return;
            norm=mul(norm,1/size);
            e=add(add(e,mul(j.direction,j.gauge)),mul(x.direction,-x.gauge));
            h=add(add(h,mul(l.direction,l.gauge)),mul(x.direction,-x.gauge));
            s->area=dot(cross(e,h),norm)/size;
            s->slope=mul(cross(sub(e,h),norm),x.gauge/size);
            norm=mul(norm,inward[f]/(x.gauge+j.gauge+l.gauge));
            s->gap=x.gauge*dot(norm,x.direction)+j.gauge*dot(norm,j.direction)+l.gauge*dot(norm,l.direction);
            s->normal=mul(norm,x.gauge);
            if(s->gap<.56||s->area<.1)active=1;
            search.cost+=wallCost(s->gap,s->area,finish);
        }
    }
    if(!active)return;
    for(int k=0;k<search.count;k++){
        Wall *s=search.star+k;
        s->minGap=(finish?floor333(s->gap,.5):min(s->gap,.54))-1e-10;
        s->minArea=(finish?floor333(s->area,0):min(s->area,.08))-1e-10;
    }
    V x=search.x=samples[first][i].direction;
    search.original=samples[first][i].original;
    if(exact)improve(&search);
    else{
        V axis=absd(x.x)<.8?(V){1,0,0}:(V){0,1,0};
        V a=unit(cross(axis,x)),b=cross(x,a);
        static const double steps[]={.36,.12,.04,.65,.28,.1,.035,.012,.004};
        for(int k=finish?3:0;k<(finish?9:3);k++)for(int r=0;r<24;r+=2){
            V trial=add(add(x,mul(a,steps[k]*trig[r])),mul(b,steps[k]*trig[r+1]));
            evaluate(&search,unit(trial));
        }
    }
    if(search.changed){
#ifdef LOCAL390
        mark390(first,i);
#endif
        samples[first][i].direction=search.best;
        if(shared)samples[1][i].direction=search.best;
    }
}
void shell(int n,int first,int second,int passes,int seams,double bound,int finish,int exact){
    if(n<2*W||n>W*H||n%W)__builtin_trap();
#ifdef LOCAL390
    reset390(n);
#endif
    inward[0]=first;inward[1]=second;
    for(int f=0;f<2;f++)for(int pass=0;pass<passes;pass++)
        for(int i=W;i<n-W;i++)update333(pass%2?n-1-i:i,f,0,bound,finish,exact);
    for(int pass=0;pass<seams;pass++)for(int c=0;c<W;c++){
        int j=pass%2?W-1-c:c;
        update333(j,0,1,bound,finish,exact);
        update333(n-W+j,0,1,bound,finish,exact);
    }
}
