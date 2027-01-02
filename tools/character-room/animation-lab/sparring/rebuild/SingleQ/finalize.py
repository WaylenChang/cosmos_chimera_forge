"""Keep the less disturbed readback for each ID. Never degrade contact to gain speed."""
from bake import *
def select(s):
    capture(s)
    doc=Asset()
    for key in load(pathq(s,'T'))['asset']['extras']['props']:doc.add_prop({'key':key,'name':key.split('-')[0]})
    doc.doc['asset']['extras']={**load(pathq(s,'T'))['asset']['extras'],'stage':'SQV','revision':31,'parent':{b:sha(pathq(s,b)) for b in 'TU'}}
    rows={b:json.loads((D/(s+'-'+b+'-audit.json')).read_bytes())['rows'] for b in 'TU'}
    edits=[]
    for a,b in zip(rows['T'],rows['U'],strict=True):
        assert a['id']==b['id']
        better=(b['slipMM']<a['slipMM'] and b['gripMM']<=a['gripMM']+.05 and b.get('tipAccel',0)<=a.get('tipAccel',0)+.5)
        choice='U' if not b['clash'] and (a['clash'] or better) else 'T'
        if choice=='U':edits.append(a['slot'])
        t,p,q,it,c=get('B',name(s,choice),a['slot'])
        c.update(selected=choice)
        doc.take(a['slot'],t,(p,q),it,c)
    out=pathq(s,'V')
    assert not out.exists()
    tmp=out.with_suffix('.partial');doc.save(tmp);tmp.rename(out)
    print(s,len(edits),edits,sha(out))
if __name__=='__main__':select(sys.argv[1])
