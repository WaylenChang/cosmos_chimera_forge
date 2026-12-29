// Preserve the release panel sequence even when an active ring spans several cuts.
#include "panel331.c"
#define POINTS 32768
#define PIECES 256
typedef struct {int first,count,width,prev,next,pad;double give,fold;} Piece;
typedef struct {V x,pattern,offset;double pitch,rest;} Vertex;
static Piece pieces[PIECES];
static Vertex vertices[POINTS];
static V origin332[POINTS],force332[POINTS],increment332[POINTS];
int pointLimit(void){return POINTS;}
int pieceLimit(void){return PIECES;}
Vertex *vertexBuffer(void){return vertices;}
Piece *pieceBuffer(void){return pieces;}
#ifdef REST386
// The topology and flat pattern are invariant during the 12 relaxation passes.
// Record every edge, including any collapsed during the first pass.
static double rest386[5*POINTS];
static int cursor386,first386;
#endif
static void link332(int i,int j,double stiffness){
#ifdef REST386
    if(cursor386>=5*POINTS)__builtin_trap();
    if(first386)rest386[cursor386]=dist(vertices[i].pattern,vertices[j].pattern);
    double rest=rest386[cursor386++];
#endif
    V edge=sub(vertices[j].x,vertices[i].x);
    double size=length(edge);
    if(size<1e-10)return;
#ifndef REST386
    double rest=dist(vertices[i].pattern,vertices[j].pattern);
#endif
    double d=stiffness*(size-rest)/size;
    force332[i]=add(force332[i],mul(edge,d));
    force332[j]=add(force332[j],mul(edge,-d));
}
static void relax332(int count,int n){
    for(int i=0;i<n;i++){
        origin332[i]=vertices[i].x;
        increment332[i]=(V){0,0,0};
    }
    for(int pass=0;pass<12;pass++){
#ifdef REST386
        cursor386=0;first386=pass==0;
#endif
        for(int i=0;i<n;i++)force332[i]=mul(sub(origin332[i],vertices[i].x),.025);
        for(int a=0;a<count;a++){
            Piece s=pieces[a];
            int w=s.width;
            for(int k=w;k<s.count;k++){
                int i=s.first+k;
                if(k%w){
                    link332(i,i-1,s.give?.4:1);
                    if(k%w>=2&&s.fold)link332(i,i-2,s.fold);
                    link332(i,i-w-1,.22);
                    link332(i-1,i-w,.22);
                }else if(s.prev>=0)link332(i,pieces[s.prev].first+k+w-1,3);
                if(k>=2*w)link332(i,i-2*w,.35);
            }
        }
        for(int a=0;a<count;a++){
            Piece s=pieces[a];
            int w=s.width,last=s.first+s.count;
            for(int i=last-1;i>=s.first+w;i--){
                if(i+w<last)force332[i]=add(force332[i],force332[i+w]);
                V edge=unit(sub(vertices[i].x,vertices[i-w].x));
                V force=add(force332[i],mul(edge,-dot(edge,force332[i])));
                int rows=(last-i+w-1)/w;
                increment332[i]=mul(force,.18/((double)rows*rows));
            }
            for(int i=s.first+w;i<last;i++){
                V edge=add(sub(vertices[i].x,vertices[i-w].x),increment332[i-w]);
                V offset=sub(resize(add(edge,increment332[i]),vertices[i].pitch),edge);
                increment332[i]=add(offset,increment332[i-w]);
                vertices[i].x=add(vertices[i].x,increment332[i]);
            }
        }
    }
}
static void ordered332(int count,int n,int relax){
    if(count<1||count>PIECES||n<1||n>POINTS)__builtin_trap();
    int rows=0,total=0;
    for(int a=0;a<count;a++){
        Piece s=pieces[a];
        if(s.first!=total||s.count<1||s.count>n-total||s.width<1||s.count%s.width)__builtin_trap();
        total+=s.count;
        if(s.count/s.width>rows)rows=s.count/s.width;
        if(s.prev<0&&s.next<0)continue;
        if((unsigned)s.prev>=(unsigned)count||(unsigned)s.next>=(unsigned)count||
           pieces[s.prev].width!=s.width||pieces[s.prev].count!=s.count||
           pieces[s.next].width!=s.width||pieces[s.next].count!=s.count)__builtin_trap();
    }
    if(total!=n)__builtin_trap();
    if(relax==1)relax332(count,n);
    int firstRow=1;
#ifdef PREFIX387
    if(relax<0)firstRow=-relax;
#endif
    for(int r=firstRow;r<rows;r++)for(int it=0;it<8;it++){
        double peak=0;
        for(int a=0;a<count;a++){
            Piece s=pieces[it%2?count-1-a:a];
            int w=s.width,first=s.first+r*w;
            if(r*w>=s.count)continue;
            for(int k=0;k<w;k++){
                int c=it%2?w-1-k:k,i=first+c;
                V x=vertices[i].x,base=vertices[i-w].x;
                double pitch=vertices[i].pitch;
                if(pitch<1e-8)continue;
                V axis=unit(sub(x,base)),force={0,0,0};
                for(int j=c-1;j<=c+1;j+=2){
                    if(j<0||j>=w)continue;
                    V d=sub(vertices[first+j].x,x);
                    double len=length(d);
                    if(len<1e-9)continue;
                    double rest=vertices[first+(c>j?c:j)].rest;
                    double err=len-min(rest*(1+s.give),max(rest,len));
                    force=add(force,mul(d,err*(err>0?1:.2)/len));
                }
                int edge=c==0||c==w-1,seam=s.next>=0&&edge;
                if(seam){
                    V d;
                    if(!c){
                        int h=pieces[s.prev].first+r*w+w-1;
                        d=add(sub(vertices[h].x,x),vertices[h].offset);
                    }else d=sub(sub(vertices[pieces[s.next].first+r*w].x,x),vertices[i].offset);
                    force=add(force,mul(d,s.give?4:1.5));
                }
                force=add(force,mul(axis,-dot(force,axis)));
                peak=max(peak,dot(force,force));
                V step=mul(force,seam?.18:edge?.72:.48);
                if(dot(step,step)>pitch*pitch*.09)step=resize(step,.3*pitch);
                vertices[i].x=add(resize(add(sub(x,base),step),pitch),base);
            }
        }
#ifdef PROOF373
        if(relax==2){
            if(r>=32)__builtin_trap();
            if(!(peak<1e-12))more373[r]|=1u<<it;
            continue;
        }
#endif
        if(peak<1e-12)break;
    }
}

void rings(int count,int n){ordered332(count,n,1);}
