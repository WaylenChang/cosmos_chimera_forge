#include "chest102.c"

// Keep the radius and angle functions identical to the browser's math
// implementation. The maximum is rounded through Float32 after each point.
void field104(float *field,double *mat,float *pos,float *w,unsigned *ids,
              unsigned *samples,int count,int arm,int side,int lining){
 int W=arm?42:80,H=arm?44:52;
 for(int j=0;j<count;j++){
  int i=lining?2*j:samples[j];
  V a=transform((V){pos[3*i],pos[3*i+1],pos[3*i+2]},mat),p={0,0,0};
  for(int h=4*i;h<4*i+4;h++){
   double weight=w[h];if(!weight)continue;
   V b=transform(a,mat+48+16*ids[h]);
   p.x+=b.x*weight;p.y+=b.y*weight;p.z+=b.z*weight;
  }
  p=transform(transform(p,mat+16),mat+32);
  double u=arm?20+p.z*100:W*(.5+angle(p.x,p.z)/6.283185307179586);
  double v=(p.y-(arm?1.02:.56))*100,r=arm?side*p.x:hypot2(p.x,p.z);
  if(lining?(v<1||v>=H-1):(v<0||v>H||r<.04))continue;
  int pad=lining?2:4;
  int top=(int)__builtin_ceil(v-pad),l=(int)__builtin_ceil(u-pad);
  int bottom=(int)__builtin_floor(v+pad),right=(int)__builtin_floor(u+pad);
  if(top<0)top=0;
  if(bottom>=H)bottom=H-1;
  for(int row=top;row<=bottom;row++){
   double y=row-v;
   for(int k=l;k<=right;k++){
    if(arm&&(k<0||k>=W))continue;
    int col=k<0?k+W:k>=W?k-W:k;
    double x=k-u,value=r-(lining?.0022:.00125)*(x*x+y*y);
    int index=row*W+col;
    if(value>field[index])field[index]=value;
   }
  }
 }
}
