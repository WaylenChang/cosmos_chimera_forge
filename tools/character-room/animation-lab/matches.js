"use strict";
// Keep reference choices independent of mixer aliases, handedness and combo phase.
function motionReferences({id,weapon}){
 const groups={
  大劍:'nio38 nio37 m56_7 m56_12 e3 m56_0 m56_10',長斧:'nio23 nio39 nio20 m65_10 m65_14 m65_5 e2 e1',重錘:'m60_5 m60_8 m60_4 e2',
  劍盾:'m58_13 m58_3 e29 e27 e28',斧盾:'e2 m65_5 e29 m58_3',單手劍:'nio33 nio34 nio35 blade m58_13 e8 m57_23 m57_6 e21',
  徒手:'nio30 nio32 nio31 e23 e10 m56_8',短刃:'e0 e6 m59_3',雙持近戰:'nio13 nio15 nio7 nio44 m59_2 m59_3 m59_9 e32',
  大鐮:'e36 m67_11 e9',長槍:'nio17 nio18 nio19 nio40 m63_8 e0 e5 m63_10 e7',軍旗:'e31 e34 m63_13',法杖:'e17 e18 e19 e34 e20',
  '鎖鐮（右鐮、左鏈）':'nio25 nio24 nio26 nio28 e30 e36 e35',魚叉:'e22 e11 e33',回力鏢:'e35 e11 e12',投石索:'e30 e35 e12',
  弓弩:'e24 m68_0 e25',弓直射:'e24 m68_8 m68_0',弓扇射:'dd11 m68_4 m68_11 e25 e12',弓曲射:'m68_7 e26 m68_6',
  手槍:'m69_7 m69_1 e12',左輪手槍:'m69_7 m69_1 m69_9 e11',吹箭:'e24 m69_7 m68_0',
  衝鋒槍:'m69_9 m69_10 m70_1',步槍:'m69_7 m70_10 m69_1',精確射手步槍:'m70_10 m69_7 m70_9',
  狙擊槍:'m70_10 m70_9 m68_8',火箭筒:'m70_11 m64_7 m70_9',機槍:'m70_1 m69_9 m70_10',
  雙管霰彈槍:'m64_6 m64_7 m69_7',霰彈槍:'m64_6 m69_7 m70_9',重型榴彈發射器:'m70_11 m64_7 m64_6',
  榴彈發射器:'m70_11 m69_12 m64_6',定點爆破:'m69_12 m70_11 e34',裝填:'m64_2 m69_7 m70_1',
  戰鬥通用:'m56_0 m57_6 m65_14 e8'
 };
 const kit=groups[weapon]||(/雙持.曲射/.test(weapon)?'e11 e12 m70_11':/雙持.散射/.test(weapon)?'e12 m64_6 m69_9':'m69_7 m69_10 e11');
 const extra=[];
 const link=(code,title)=>extra.push({code,title});
 if(/flurry/.test(id)){
  link('IFYjnxGgrrI','魔物獵人 · 多場空中迴旋亂舞');
  link('fuE39cO1qks&t=757s','荒野 · 雙刀動作 12:37');
 }else if(/hit_|stagger|knockdown|break|defeated/.test(id)){
  link('BG7-1GUqaig','夜之君臨 · 受擊反應');link('hX2rM4X3CpE','艾爾登法環 · 失衡');
 }else if(/盾/.test(weapon)){
  link('ajEycEQy9tg','羅馬之子 · 競技場');link('95-bQKt4uU0','羅馬之子 · 近身連擊');
 }else if(/大鐮/.test(weapon))link('GlybZFSRuuk','血源詛咒 · 葬送之刃');
 else if(/鎖鐮/.test(weapon))link('4Op57Q85c1M','仁王 2 · 鎖鐮');
 else if(/斧/.test(weapon))link('GBiQoxoRBWM','黑暗靈魂 3 · 大斧');
 else if(/吹箭/.test(weapon)){link('SZzEj2sZgek','對馬戰鬼 · 吹箭');link('z4r48rPq7e4','對馬戰鬼 · 毒針');}
 else if(/投石/.test(weapon)){link('zrRzBgJEgvc','瘟疫傳說 · 投石索');link('HyRS060_Vxk','瘟疫傳說 · 戰鬥');}
 else if(/回力/.test(weapon)){link('1VsqWuY8GaM','薩爾達 · 三叉回力鏢');link('vC_I6NscoU8','薩爾達 · 回力鏢挑戰');}
 else if(/弓/.test(weapon))link('6D0x3KLl8jA','荒野 · 弓操作');
 else if(/裝填/.test(weapon)){link('Vn1T2kBkMuI','碧血狂殺 2 · 裝填');link('kCmtSWA6ARM','碧血狂殺 2 · 換彈');}
 else if(/槍|射|筒|爆破|發射器/.test(weapon)&&weapon!=='長槍'){
  link('UlzU3CEU9uk','GTA V · 第三人稱武器');link('qtJqRAqmZTs','GTA V · 射擊與裝填');
 }else if(/劍|短刃/.test(weapon))link('LZJwZEyShM4','隻狼 · 流派招式');
 const rules=[
  [/dual_flurry/,'雙刀空轉','nio42 nio2 nio5 nio11 nio0 nio12 nio41 nio8 helm rise4 now5 m59_5 e32 m67_7 m59_6 m59_11'],
  [/dual_jump/,'雙刀跳斬','nio42 nio2 nio11 nio5 rise6 m59_11'],
  [/dual_cross|melee_front_[lr]/,'雙刀交斬','nio43 nio44 nio15 m59_3'],
  [/dual_sweep|melee_sweep_[lr]/,'雙刀橫掃','nio13 nio3 nio42 m59_2'],
  [/^chr_atk_dash_[lr]$/,'雙刀突進','nio7 nio3 m59_3'],
  [/spear_2h_whirlwind/,'連續突刺','nio17 nio40 e0 m63_8 m63_10 e5'],
  [/spear_2h_sweep/,'長槍橫掃','nio18 m63_13 e14'],
  [/spear_2h_rise/,'長槍上挑','nio19 m63_10'],
  [/axe_2h_whirlwind/,'長斧迴旋','nio20 e1 e14'],
  [/axe_2h_front/,'長斧劈砍','nio23 nio39 m65_14'],
  [/sword_2h_dash/,'大劍進身','nio37 e3 m56_8 m56_0 e1'],
  [/sword_2h_sweep/,'大劍橫掃','nio38 e1 e8 m57_23 e9'],
  [/sword_1h_sweep/,'刀劍橫掃','nio33 nio34 nio35 m58_10 e8'],
  [/sickle_chain_throw_jump/,'鎖鐮騰空','nio28 nio26'],
  [/sickle_chain_throw_sweep/,'鎖鐮環掃','nio24 nio26 e30'],
  [/bow_.*jump/,'跳躍射擊','dd12 m68_6 m68_11'],
  [/unarmed.*sweep/,'拳腳旋擊','nio31 nio30 e10'],
  [/unarmed.*jump/,'騰空拳擊','nio30 e10'],
  [/sup_war_banner/,'插旗與號令','e31 e34 e19'],
  [/atk_staff_2h_line/,'直線施放','e15 e20 e21'],
  [/atk_sword_shield_guard_front/,'盾擊與刺擊','e29 e27 m58_7 e5'],
  [/atk_sword_1h_dash/,'前衝突刺','e5 e7 m58_4'],
  [/atk_unarmed_fist_dash/,'踏步近身','e23 e10 m56_8'],
  [/atk_dual_spin/,'雙刀迴旋','nio13 nio42 nio43 m59_5 m59_3 e32'],
  [/whirlwind|charged_spin|dual_spin|melee_burst/,'旋轉發力','e1 e4 e14 m57_12 e16'],
  [/spear_2h_ranged|banner_2h_ranged/,'擲槍','e22 e33 e11'],
  [/staff_2h_arc/,'上舉施放','e34 e17 e33'],
  [/staff_2h_cone/,'展開施放','e18 e19 e12'],
  [/parry|perfect_block/,'反擊時機','e37 zb1 night1 m58_3 m63_10'],
  [/hit_|break|knockdown|stagger|defeated/,'受力與失衡','m56_2 m58_3 m63_0 e38'],
  [/block|guard$|def_/,'防禦支撐','e28 m63_0 m56_2 m70_5'],
  [/roll|dodge/,'迴避步法','zk5 zr3 e39 m59_4 m58_1 m60_7'],
  [/jump/,'起跳與落地',/弓|射|槍/.test(weapon)&&weapon!=='長槍'?'m68_6 m69_10 m67_16':'zk8 m67_16 m58_8 e3 m59_11'],
  [/rise/,'低姿起身','m60_4 m56_10 m65_5'],
  [/dash|run/,'衝刺進身',weapon==='長槍'?'e13 m63_9 m63_8':/盾/.test(weapon)?'e27 m58_4 m58_7':'m65_10 m58_4 m57_15 e13'],
  [/bow_.*sweep/,'側向射擊','m68_11 m68_6 e25'],
  [/(ranged|smg|sniper|cannon|marksman|revolver|rocket|blowgun|burst_target).*sweep/,'橫移瞄準','m69_10 m69_1 m69_9'],
  [/sweep|reap/,'橫向揮擊',weapon==='長槍'?'m63_13 e14 m67_11':/盾/.test(weapon)?'m58_10 e29 m58_13':'e1 e8 m57_23 e9'],
  [/sneak|crouch/,'重心轉移','m58_1 e39 m60_7'],
  [/walk|idle|watch/,'持械站姿',''],
  [/draw|sheathe|moveset/,'拔收與切換','m57_6 m56_0 m65_14']
 ];
 const [,focus,phase]=rules.find(([test])=>test.test(id))||[null,'武器與發力',''];
 const refs=new Map();
 if(id.includes('dual_flurry')){
  for(const key of phase.split(' '))refs.set(key,({
   nio42:'側向翻斬',nio2:'騰空轉身',nio5:'倒旋下鑽',nio11:'前翻落斬',nio0:'起跳上撈',nio12:'雙刀騰空',
   nio8:'上躍旋斬',nio41:'上躍旋斬',helm:'前空翻連斬',rise4:'短距迴旋',now5:'連續輪轉',
   m59_6:'誤追風險',m59_11:'誤追風險',m67_7:'棍術參考',m59_5:'空中連擊',e32:'單刀參考'
  })[key]);
  return {refs,extra};
 }
 for(const [reason,keys] of [[focus,phase],[/射手|狙擊|雙持.|筒|吹箭|槍|回力鏢|徒手|魚叉|投石|定點|裝填|切換|發射器/.test(weapon)&&!['長槍','雙持近戰'].includes(weapon)?'近似發力':'持械參考',kit]]){
  for(const key of keys.split(' ').filter(Boolean))if(!refs.has(key))refs.set(key,reason);
 }
 return {refs,extra};
}
