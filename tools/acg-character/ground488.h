// Continuation of the 428 material grid at a horizontal support in world space.
// Carry both walls around a shared rolling contact, then relax edge lengths
// against the incoming solution. Leave the existing arm and seam supports fixed.
static void ground488(void){
 const double level=.006,rad=.042;
 double lowest=1.;
 for(int i=0;i<2*L;i++)lowest=min(lowest,q[i].y);
 if(lowest>=level)return;
 V before[2*L];
 double side=rest[0].x<0?-1.:1.;
 const double gain=smooth(0,.02,level-lowest);
 // Toward the free side of the sleeve, never toward the midline.
 for(int i=0;i<2*L;i++){
  V p=q[i];before[i]=p;
  if(p.y>=level+rad||i%57==0)continue;
  double a=(level+rad-p.y)/rad,b=min(a,PI/2);
  double shift=rad*(1-cosine(b)+(a-b));
  q[i].x+=side*shift*gain;
  q[i].y=max(level,p.y+gain*rad*(a-sine(b)));
 }
 // Hold contacting rows up during relaxation. Use fixed original lengths,
 // alternating forward and reverse sweeps over warp and weft.
 for(int pass=0;pass<8;pass++){
  for(int j=0;j<2*L;j++){
   int i=(pass&1)?2*L-1-j:j;
   if(before[i].y>.11)continue;
   for(int axis=0;axis<2;axis++){
    if((axis?i%L<57:i%57==0))continue;
    int k=i-(axis?57:1);
    V d=sub(q[k],q[i]);
    double length=len(d);
    if(length<.0000001)continue;
    double change=(length-len(sub(before[k],before[i])))/length;
    double u=i%57?smooth(.108,.04,before[i].y):0;
    double v=k%57?smooth(.108,.04,before[k].y):0;
    q[i]=add(q[i],d,.43*u*change);
    q[k]=add(q[k],d,-.43*v*change);
    if(u>0)q[i].y=max(level,q[i].y);
    if(v>0)q[k].y=max(level,q[k].y);
   }
  }
  seam416();
 }
}
