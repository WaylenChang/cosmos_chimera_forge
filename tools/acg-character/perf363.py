"""Share products within one waist pose and combine 361 with 362."""
import perf329
import perf361
import perf362
from perf329 import release

room=release.BASE/'perf363'
port=19173


def transform(source,binary,room=room):
    src=perf361.arm_probes(perf362.transform(source,binary,room))
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    change('   for(const {offset,m:frame,inv} of table.values()){',"""   // This pose map is local to one waist evaluation. Bone worlds and
   // inverse bind matrices are constant while its material cuts are solved.
   const sk=m.skeleton;
   let products=pose?.get(sk);
   if(pose&&!products){
    products=sk.bones.map((b,i)=>new M().multiplyMatrices(b.matrixWorld,sk.boneInverses[i]));
    pose.set(sk,products);
   }
   for(const {offset,m:frame,inv} of table.values()){""")
    change("""     bone.multiplyMatrices(m.skeleton.bones[k].matrixWorld,m.skeleton.boneInverses[k]);
     for(let l=0;l<16;l++)frame.elements[l]+=w*bone.elements[l];""",
           """     const current=products?products[k]:bone.multiplyMatrices(sk.bones[k].matrixWorld,sk.boneInverses[k]);
     for(let l=0;l<16;l++)frame.elements[l]+=w*current.elements[l];""")
    return src


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf362.compile_cloth(room))
