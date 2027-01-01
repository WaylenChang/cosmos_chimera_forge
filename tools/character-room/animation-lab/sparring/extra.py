"""Expose every non-calibration donor take as a separate unmounted reference."""
from pack import *
from prepare import sole
from rig import load
names="""蹲走 蹲姿 跳舞 倒下 駕駛 跪姿修理 胸部受擊 頭部受擊 待機 站姿交談 持火把 互動 慢跑
落地 滯空 起跳 桌面拾取 手槍下瞄 手槍平瞄 手槍上瞄 手槍待機 手槍換彈 手槍射擊 後手直拳 拳擊入架 刺拳
推動 翻滾 翻滾含位移 入座 起身 坐姿 坐姿交談 施法起手 施法收勢 施法待機 施法釋放 衝刺 游泳 踩水
劍擊 劍擊含位移 持劍待機 正式步行 走路""".split()
def build():
    folder=OUT/'library';path=folder/'manifest.json';m=json.loads(path.read_bytes())
    doc=Asset();clips={};ret=donor()
    ids=[a['name'] for a in load(OUT/'ual.glb')['animations'] if a['name']!='A_TPose']
    assert len(ids)==len(names)==45
    for k,title in zip(ids,names):
        t,pos,rot=ret(k);floor=sole(pos,rot)
        assert np.all(np.diff(t)>0) and np.isfinite(rot).all()
        if not k.startswith(('Swim','Roll','Death','Jump','Sitting','Punch_')):
            d=gaussian_filter1d(np.clip(.003-floor,-.09,.09),1)
            pos[:,1:,1]+=d[:,None]
        meta=dict(id=k,label=title,source='Quaternius CC0',frames=len(t),duration=float(t[-1]),
                  note=k+'　·　Quaternius CC0　·　未掛道具的原始動作轉接')
        doc.take(k,t,(pos,rot),{},meta);clips[k]=meta
    file=folder/'quaternius.glb'
    doc.doc['asset']['extras']=dict(source=SOURCE,sha256=PIN,license='CC0')
    doc.save(file);r=dict(stem='quaternius',label='開源・Quaternius (45)',clips=clips,sha256=sha(file))
    m['rows']=[r]+[x for x in m['rows'] if x['stem']!='quaternius']
    m['stats']['donor']=len(ids)
    path.write_text(json.dumps(m,ensure_ascii=False,allow_nan=False),encoding='utf8')
    print('CC0',len(clips),sha(file))
if __name__=='__main__':build()
