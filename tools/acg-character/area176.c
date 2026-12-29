// Both the pattern and the moving grid use the diagonal shared by
// the actual silk and binding triangles. Return twice their area.
double area176(int panel){
 side=panel;
 double sum=0;
 for(int i=0;i<N;i++)grad[i]=(V){0};
 for(int i=0;i<N-W;i++)if(i%W<W-1){
  sum+=triangle(i,i+1,i+W+1);
  sum+=triangle(i,i+W+1,i+W);
 }
 return sum;
}
void pressure(double rest){
 V *p=data.p;
 double sum=area176(side),norm=0;
