// A miss against every current leaf certifies the entire group. Any
// overlap retains the original per-triangle traversal and minimum hit id.
static unsigned skipped378;
unsigned rejected378(void){return skipped378;}
static int near378(Bounds365 box){
 for(int i=0;i<end365;){
  Node365 *node=tree365+i;
  if(!overlap365(node->box,box)){i=node->skip;continue;}
  if(node->end)return 1;
  i++;
 }
 return 0;
}
static int groups378(int count,int activeOnly,int reuse){
 int hits=0;
 for(int start=0;start<count;start+=GROUP378){
  int used=0,index[GROUP378];
  Bounds365 all;
  for(int i=start;i<start+GROUP378&&i<count;i++){
   Tri365 t=wall365[i];
   if((unsigned)t.a>=WALL365||(unsigned)t.b>=WALL365||(unsigned)t.c>=WALL365)__builtin_trap();
   if(reuse&&!(dirty365[t.a]|dirty365[t.b]|dirty365[t.c]))continue;
   if(activeOnly&&!(active365[t.a%57]|active365[t.b%57]|active365[t.c%57]))continue;
   Bounds365 one=box365(cloth365[t.a],cloth365[t.b],cloth365[t.c]);
   all=used?merge365(all,one):one;
   index[used++]=i;
  }
  if(!used)continue;
  if(used>1&&!near378(all)){skipped378+=used;continue;}
  for(int j=0;j<used;j++){
   int i=index[j];
   Tri365 t=wall365[i];
   int id=visit365(cloth365[t.a],cloth365[t.b],cloth365[t.c]);
   if(id==ARM365)continue;
   hits365[hits][0]=i;hits365[hits++][1]=id;
  }
 }
 return hits;
}
