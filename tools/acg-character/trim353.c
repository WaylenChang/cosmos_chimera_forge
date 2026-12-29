// Preserve the two different convergence tests, original sweep directions
// and fixed attachment ring. Only the scratch capacity is shared.
#include "unfold347.c"
typedef struct {int a,b;double length;} Edge353;
static Edge353 links353[6*MAX];
Edge353 *edges353(void){return links353;}
int fit353(int n,int edges,int pipe){
    if(n<1||n>MAX||edges<0||edges>6*MAX)__builtin_trap();
    double initial=0,energy=0;
    for(int i=0;i<edges;i++){
        Edge353 *e=links353+i;
        if((unsigned)e->a>=(unsigned)n||(unsigned)e->b>=(unsigned)n)__builtin_trap();
        if(pipe)continue;
        e->length=dist(pattern[e->a],pattern[e->b]);
        double error=absd(dist(outer[e->a],outer[e->b])-e->length);
        initial=max(initial,error);energy+=error*error;
    }
    if(!pipe&&initial<.00001)return 0;
    double best=initial;
    for(int pass=0;pass<(pipe?120:16);pass++){
        double peak=0;
        for(int j=0;j<edges;j++){
            Edge353 e=links353[((pass&1)^pipe)?edges-1-j:j];
            V *a=outer+e.a,*b=outer+e.b,d=sub(*b,*a);
            double size=length(d);
            if(size<1e-10||(pipe&&size<=e.length))continue;
            double diff=size-e.length;
            peak=max(peak,absd(diff));
            if(pipe){
                d=mul(d,.84*(1-e.length/size));
                *a=add(*a,d);*b=sub(*b,d);
            }else{
                double scale=(gauge[e.a]||gauge[e.b]?1:.5)*diff/size;
                if(!gauge[e.a])*a=add(*a,mul(d,scale));
                if(!gauge[e.b])*b=add(*b,mul(d,-scale));
            }
        }
        if(pipe){if(peak<1e-7)break;continue;}
        if(pass%4==3||peak<.00001){
            double worst=0,score=0;
            for(int j=0;j<edges;j++){
                Edge353 e=links353[j];
                double d=dist(outer[e.a],outer[e.b])-e.length;
                score+=d*d;worst=max(worst,absd(d));
            }
            if(worst<best&&score<energy){
                best=worst;
                for(int j=0;j<n;j++)lining[j]=outer[j];
            }
            if(peak<.00001)break;
        }
    }
    return pipe||best<initial;
}
