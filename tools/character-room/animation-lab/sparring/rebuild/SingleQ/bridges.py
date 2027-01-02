from bake import *
rows=json.loads((D/'joins.json').read_bytes())
for r in rows:
    props=r.pop('props')
    r['overlap']=0
    if not props:continue
    pieces=[]
    for slot in zip(*props):
        mat=np.array([m for k,m in slot]).reshape(-1,4,4).transpose(0,2,1)
        pieces.append(list(contact.bounds(slot[0][0],mat[:,:3,3],mat[:,:3,:3])))
    r['overlap']=int(contact.check(*pieces).sum())
    if r['overlap']:print(r['stem'],r['from'],r['overlap'])
dump(D/'bridge-audit.json',rows)
print(len(rows),sum(r['count'] for r in rows),sum(r['overlap'] for r in rows))
