"""Lossless timebase transfer of all active body channels, excluding clothing, add-ons and props."""
from prepare import sole
from rig import *
from collections import defaultdict,Counter
import re

SOURCE=ROOT/'.local/ag03lab/actor.glb'
CAT=json.loads((ROOT/'.local/pose-lab/rows.json').read_bytes())
KNOWN={r['id']:r['name'] for r in CAT}
extra="""
walk 行走
walk_bwd 後退
run 跑步
idle 站立待機
idle_long 長待機
strafe_left 左移
strafe_right 右移
sprint_enter 起跑
sprint 衝刺
sprint_exit 煞停
sneak_idle 潛行待機
sneak_move 潛行移動
jump 跳躍
jump_forward 前跳
jump_backward 後跳
jump_left 左跳
jump_right 右跳
jump_start 起跳
jump_loop 滯空
jump_land 落地
land_heavy 重落地
crouch_enter 蹲下
crouch_idle 蹲姿
crouch_exit 起身
crouch_jump 蹲跳
crouch_move 蹲行
crouch_roll 蹲姿翻滾
fly_idle 飛行懸停
fly_move 飛行前進
swim_idle 踩水
swim_move 游泳
dive_idle 潛水待機
dive_move 潛泳
glide 滑翔
fall_freefall 自由落體
climb_enter 攀爬起步
climb_idle 攀附
climb_move 攀爬
climb_exit 攀爬結束
ledge_hang 懸掛
ledge_climb_up 攀上平台
vault_obstacle 翻越障礙
mount_idle 騎乘待機
mount_run 騎乘奔跑
fish_cast 拋竿
fish_reel 收線
fish_wait 等待上鉤
fish_catch 起魚
gather_forage 採集
gather_chop 砍伐
gather_dig 挖掘
mine_pick 採礦
craft_forge 鍛造
craft_water 取水
craft_mix_alchemy 調製藥劑
cook_chop_prep 切菜
cook_camp 營火料理
farm_plant 播種
backpack_open 開背包
handbook_open 翻閱手冊
talk_gesture 談話手勢
talk_idle 談話站姿
sit_chair_enter 入座
sit_chair_idle 坐姿待機
sit_chair_talk 坐姿交談
sit_chair_exit 離座
emote_greet 打招呼
emote_head_nod 點頭
emote_no 搖頭
victory 勝利
interact_pickup 拾取物品
pickup_table 桌面取物
pickup_kneeling 跪姿拾取
putdown 放下物品
coop_pass_drink_a 遞飲料
coop_pass_drink_b 接飲料
item_use_self 對自己使用道具
item_use_other 對他人使用道具
command_point 指向目標
command_attack 指揮攻擊
command_recall 召回指令
command_overload 超載指令
throw_bead 投珠
throw_cube 投擲方塊
throw_card 擲卡
field_deploy 展開力場
trap_place 設置陷阱
revive_ally 救援隊友
recall 召回
summon 召喚
sup_ally 支援隊友
sup_self 自我支援
sup_war_banner_plant 插戰旗
weapon_draw 拔武器
weapon_sheathe 收武器
moveset_switch 切換架勢
moveset_forced_switch 強制換式
bow_notch 搭箭
bow_2h_draw 拉弓
bow_aim_idle 瞄準
bow_2h_release 放箭
reload_2h 雙手換彈
"""
for line in extra.strip().splitlines():
    k,v=line.split(' ',1);KNOWN['chr_'+k]=v
for side,txt in [('l','左'),('r','右')]:
    for deg in ['90','180']:
        KNOWN['chr_turn'+deg+'_'+side]=txt+'轉 '+deg+'°'
        KNOWN['chr_turn_'+('left' if side=='l' else 'right')+'_'+deg]=txt+'轉 '+deg+'°（第二組）'
for size in 'xs s m l xl'.split():KNOWN['chr_pet_'+size]='撫摸夥伴 '+size.upper()

GROUPS=[
 ('locomotion','行走與轉身','walk run idle sprint strafe turn sneak crouch'),
 ('jump','跳躍與攀爬','jump land climb ledge vault fall'),
 ('travel','水中、空中與騎乘','fly glide swim dive mount'),
 ('craft','採集與製作','fish gather mine craft cook farm'),
 ('social','交談與情緒','talk sit emote victory pet'),
 ('object','物件與合作','interact backpack handbook pickup putdown coop item'),
 ('support','指令與支援','command throw field trap revive recall summon sup'),
 ('gear','收放與持械','weapon moveset bow reload wpn'),
 ('general','通用戰鬥','')]
def category(k):
    if k.startswith(('chr_atk_','chr_def_','chr_adv_','chr_hit_')):
        suffix=k.split('_',2)[2]
        for a in sorted(BANK['actors'],key=lambda v:-len(v['stem'])):
            if suffix==a['stem'] or suffix.startswith(a['stem']+'_'):return a['stem']
    for id,label,words in GROUPS[:-1]:
        if any(k[4:].startswith(word) for word in words.split()):return id
    return 'general'
def title(k):
    if k in KNOWN:return KNOWN[k]
    for end,label in [('_short','短'),('_medium','中'),('_dagger','短刃'),('_wand','杖'),('_hammer','錘')]:
        if k.endswith(end) and k[:-len(end)] in KNOWN:return KNOWN[k[:-len(end)]]+'・'+label
    return k[4:].replace('_',' ')

def extract():
    assert sha(SOURCE)==BANK['pins']['amemori_sumiha-astra_fit.glb']
    doc=load(SOURCE);buf=np.memmap(SOURCE,'u1','r')
    start=28+struct.unpack_from('<I',buf,12)[0]
    def values(i):
        acc=doc['accessors'][i];v=doc['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126 and 'byteStride' not in v
        n=acc['count'];offset=start+v.get('byteOffset',0)+acc.get('byteOffset',0)
        w={'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]
        a=np.frombuffer(buf,'<f4',count=n*w,offset=offset).reshape(n,w)
        assert np.isfinite(a).all()
        return a
    active={c['target']['node'] for c in doc['animations'][0]['channels']}
    keys={j:BONES.index(o['name']) for j,o in enumerate(doc['nodes']) if o.get('name') in BONES and j in active}
    assert len(keys)==53
    def motion(anim):
        sam=anim['samplers'];sid=sam[0]['input'];t=values(sid).ravel()
        assert t[0]==0 and np.all(np.diff(t)>0)
        xyz=np.tile(LOCAL[:,:3,3],(len(t),1,1));rot=np.tile(LOCAL[:,:3,:3],(len(t),1,1,1))
        used=set()
        for c in anim['channels']:
            node=c['target']['node'];kind=c['target']['path']
            if node not in keys:continue
            j=keys[node];s=sam[c['sampler']]
            assert s['input']==sid and s.get('interpolation','LINEAR')=='LINEAR'
            a=values(s['output'])
            if kind=='translation':xyz[:,j]=a
            elif kind=='rotation':rot[:,j]=matrix(a);used.add(j)
            else:assert np.allclose(a,1)
        assert len(used)==53,(anim['name'],len(used))
        for j,parent in enumerate(PARENTS):
            if parent<0:continue
            xyz[:,j]=xyz[:,parent]+mul(rot[:,parent],xyz[:,j])
            rot[:,j]=rot[:,parent]@rot[:,j]
        return t,xyz,rot
    return doc['animations'],motion
def make():
    anims,motion=extract();groups=defaultdict(list);folder=OUT/'library';folder.mkdir(exist_ok=True)
    for o in anims:groups[category(o['name'])].append(o)
    labels={k:v for k,v,_ in GROUPS}
    for a in BANK['actors']:labels[a['stem']]='持械・'+a['label']
    rows=[];ids=set();stats=Counter()
    for key,label in labels.items():
        if not groups[key]:continue
        a=Asset();clips={}
        for o in groups[key]:
            id=o['name'];assert id not in ids;ids.add(id)
            t,xyz,rot=motion(o);floor=sole(xyz,rot)
            meta=dict(id=id,label=title(id),frames=len(t),duration=float(t[-1]),source='C150 / 828C',
                      note=id+'　·　全身骨架，省略道具與場景',floorMin=float(floor.min()))
            a.take(id,t,(xyz,rot),{},meta)
            clips[id]=meta
            stats['keys']+=len(t);stats['takes']+=1
            if key in ('locomotion','jump','craft','social','object','support') and not re.search('climb|ledge|vault|fall|jump_loop',id):
                # Correct actual floor intrusion only. Keep the existing contact-free and airborne intervals.
                d=np.maximum(.001-floor,0)
                if .003<d.max()<.115:
                    d=np.maximum(d,gaussian_filter1d(d,1.6))
                    xyz[:,1:,1]+=d[:,None]
                    b=dict(meta,note=id+'　·　B 鞋底支撐修正，保留原始節奏',floorMin=float(sole(xyz,rot).min()))
                    a.take(id+'_support',t,(xyz,rot),{},b)
                    meta['refined']=id+'_support';stats['support']+=1
        a.doc['asset']['extras']={'source':BANK['pins'],'group':key}
        file=folder/(key+'.glb');a.save(file)
        rows.append(dict(stem=key,label=label+' ('+str(len(clips))+')',sha256=sha(file),clips=clips))
        print('body',key,len(clips),stats['takes'],flush=True)
    assert len(ids)==len(anims)==1653
    print('body totals',dict(stats))
    (folder/'manifest.json').write_text(json.dumps(dict(rows=rows,stats=stats,pins=BANK['pins']),ensure_ascii=False,allow_nan=False),encoding='utf8')
if __name__=='__main__':make()

