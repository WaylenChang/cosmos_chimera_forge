// Keep all row projections in the same memory as the subsequent ring solve.
#include "material354.c"
typedef struct {V raw;double join;} Rest355;
typedef struct {V axis,normal,a;double gain,tension,enabled;} Route355;
static Rest355 rest355[POINTS];
static Route355 routes355[PIECES];
void *inputs355(int kind){return kind?(void *)routes355:(void *)rest355;}

static V project355(int i,int w,double pitch){
    V prev=vertices[i-w].x,t=sub(rest355[i].raw,rest355[i-w].raw);
    if(dot(t,t)<1e-16)t=sub(prev,vertices[i-2*w].x);
    if(dot(t,t)<1e-16)t=sub(rest355[i].raw,prev);
    double reach=length(t);
    V correction=sub(rest355[i-w].raw,prev);
    if(dot(correction,correction)>.49*reach*reach)correction=resize(correction,.7*reach);
    return add(prev,resize(add(t,correction),pitch));
}
static V bend355(int k,V x,V origin,double pitch){
    Route355 *r=routes355+k;
    double t=dot(r->axis,x)-dot(r->axis,r->a);
    if(t<.012||t>.34)return x;
    double radius=(pieces[k].give?.081:.093)-.075*max(0,t-.095);
    double height=dot(r->normal,x)-dot(r->normal,r->a);
    if(height>=radius)return x;
    V dir=sub(x,origin);
    double v=dot(dir,r->normal);
    dir=add(dir,mul(r->normal,-v));
    if(v>=.92*pitch||dot(dir,dir)<1e-15)return x;
    double u=min(1,max(0,(t-.012)/(.064-.012)));
    double d=v+r->gain*(u*u*(3-2*u))*min(radius-height,.92*pitch-v);
    return add(add(origin,mul(r->normal,d)),resize(dir,__builtin_sqrt(max(0,pitch*pitch-d*d))));
}
static int coupledRows355(int count,int total,int passes,int split){
    if(count<1||count>PIECES||total<1||total>POINTS||passes<1)__builtin_trap();
    int seen[PIECES]={0},group[PIECES],jobs=0;
    for(int start=0;start<count;start++){
        if(seen[start])continue;
        int n=0,width=0,closed=pieces[start].next>=0;
        Piece first=pieces[start];
        if(first.width<1||first.count<1||first.count%first.width)__builtin_trap();
        for(int k=start;k!=-1;){
            if((unsigned)k>=(unsigned)count)__builtin_trap();
            if(seen[k]){if(k!=start)__builtin_trap();break;}
            Piece p=pieces[k];
            if(p.width!=first.width||p.count!=first.count||p.first<0||p.first>total-p.count||
               (closed&&((unsigned)p.prev>=(unsigned)count||pieces[p.prev].next!=k)))__builtin_trap();
            seen[k]=1;group[n++]=k;width+=p.width;k=p.next;
        }
        if(width>MAX)__builtin_trap();
        for(int r=1;r<first.count/first.width;r++){
            int z=0;
            for(int j=0;j<n;j++){
                int k=group[j];Piece p=pieces[k];
                for(int c=0;c<p.width;c++,z++){
                    int local=r*p.width+c,i=p.first+local;
                    Vertex *a=vertices+i;
                    V x=r>1?project355(i,p.width,a->pitch):a->x,prev=vertices[i-p.width].x;
                    if(routes355[k].enabled)x=bend355(k,x,prev,a->pitch);
                    double len=c?min(a->rest*(1+p.give),max(a->rest,dist(x,row[z-1].pos))):
                        closed?rest355[pieces[p.prev].first+local+p.width-1].join:0;
                    row[z]=(Point){x,prev,a->pitch,len};
                }
            }
            solve(width,closed,passes,routes355[start].tension);
            jobs++;
            z=0;
            for(int j=0;j<n;j++){
                Piece p=pieces[group[j]];
                for(int c=0;c<p.width;c++)vertices[p.first+r*p.width+c].x=row[z++].pos;
            }
        }
    }
    if(split)relax332(count,total);else rings(count,total);
    return jobs;
}

int coupled355(int count,int total,int passes){return coupledRows355(count,total,passes,0);}
