"""Run serial mounted checks in the existing 19383 browser with a failure watchdog."""

import os
import sys
import json
from motion803_stage import STAGE, OUT, META, ENTRY, URL, Before, m, read, write
from measure328 import run
import motion797_bench as bench

monitor = bench.monitor
monitor.__file__ = __file__
log = monitor.log


def controls(focused=False):
    menu = read(OUT / "menu.json")
    rows = read(OUT / "trial.json")
    cases = [
        dict(
            clip=r["clip"],
            camera=r["camera"],
            held=r["held"],
            stem=menu["actions"][r["clip"]]["stem"],
        )
        for r in rows
        if not r.get("baseClip")
    ]
    if focused:
        cases = [
            r
            for r in cases
            if r["clip"]
            in {
                "chr_adv_banner_2h_walk",
                "chr_def_unarmed_guard",
                "chr_hit_unarmed_front",
                "chr_atk_unarmed_jump",
                "chr_def_bow_arc_block",
                "chr_adv_sword_2h_run",
                "chr_atk_dual_flurry",
                "chr_adv_dual_walk",
                "chr_def_sword_1h_block",
                "chr_hit_sword_shield_guard_front",
                "chr_atk_axe_hammer_2h_whirlwind",
                "chr_atk_banner_2h_dash",
                "chr_adv_dagger_wand_1h_run",
                "chr_adv_sword_1h_run",
            }
        ]
    probe = """(()=>{
 const pick=(key,value)=>{
   const el=$(key);
   el.value=value;
   if(value!==el.value)throw Error('Unknown option '+value);
   el.dispatchEvent(new Event('change',{bubbles:true}));
 };
 const fixed=window.playback96;
 fixed.stop();cancelAnimationFrame(frame);
 function test(fn){
   window.freeze=true;try{fn()}finally{window.freeze=false}
   fixed.pump(1000);while(fixed.due())fixed.pump(1000);fixed.render();
   return views[0];
 }
 const samples=[],heads=[],weapons=$('combat803-weapon');
 if(weapons.options.length!==40)throw Error('Weapon count');
 for(const o of weapons.options){
   const v=test(()=>pick('combat803-weapon',o.value));
   if(window.armed803.menu[v.clip.name]?.stem!==o.value)throw Error('Family '+o.value+' got '+v.clip.name);
   const shown=[...$('combat794-actions').options].filter(o=>o.value&&!o.hidden);
   if(!shown.every(a=>window.armed803.menu[a.value].stem===o.value)||shown.length<5)throw Error('Wrong actions '+o.value);
 }
 for(const r of CASES){
   const v=test(()=>pick('combat794-actions',r.clip));
   const expected=window.armed803.resolve(r.clip);
   const kit=v['kit'+r.camera];
   if(v.clip.name!==expected||weapons.value!==r.stem||$('combat794-actions').value!==r.clip||
      (r.camera===446?!v.bow446:r.camera?!kit?.[r.held]:!!v.studioProp))
      throw Error('Mount '+JSON.stringify([r,expected,v.clip.name,v.studioPropId,weapons.value]));
   if(r.camera===548&&kit.shield.visible)throw Error('Unexpected shield');
   const kits=Object.keys(v).filter(k=>/^kit[0-9]+$/.test(k)&&v[k]);
   if(kits.length!==(r.camera&&r.camera!==446?1:0))throw Error('Stale kit '+r.clip+' '+kits);
   samples.push(v.clip.name);
 }
 test(()=>pick('combat794-actions','chr_atk_dual_jump'));
 for(const l of $('combat794-left').options)for(const r of $('combat794-right').options){
   const v=test(()=>{pick('combat794-left',l.value);pick('combat794-right',r.value)});
   const key=v.clip.name;
   if(key!==window.armed803.resolve('chr_atk_dual_jump')||!v.kit613.left.visible||!v.kit613.right.visible)throw Error('Dual '+key);
   heads.push([l.value,r.value,key]);
 }
 for(const base of ['chr_atk_sword_shield_guard_jump','chr_atk_sword_1h_jump']){
   test(()=>pick('combat794-actions',base));
   for(const r of $('combat794-main').options){
     const v=test(()=>pick('combat794-main',r.value));
     if(v.clip.name!==window.armed803.resolve(base))throw Error('Single '+r.value);
     heads.push([base,r.value,v.clip.name]);
   }
 }
 const idle=[...asset.actualClips].find(([,c])=>c.name==='chr_idle');
 const v=test(()=>pick('clipSelect',idle[0]));
 if(v.clip.name!=='chr_idle'||v.studioProp)throw Error('Idle restore');
 return {clip:v.clip.name,samples,heads};
})()""".replace("CASES", json.dumps(cases))

    if focused:
        probe = probe.replace(
            "for(const o of weapons.options){",
            """if(weapons.getBoundingClientRect().width<100)throw Error('Hidden picker');
        if([...$('combat794-actions').querySelectorAll('optgroup')].length!==4)throw Error('Category count');
        for(const o of [...weapons.options].filter(o=>['unarmed','dual','axe_2h','banner_2h','sword_1h','bow_line'].includes(o.value))){""",
        )
        probe = probe.replace(
            "for(const r of $('combat794-right').options){",
            """for(const r of $('combat794-right').options){
          if(l.value!==r.value&&!['sword:dagger','dagger:sword'].includes(l.value+':'+r.value))continue;""",
        )

    def edit(code, old, folder):
        code = code.replace(json.dumps(old), json.dumps(probe)).replace(
            "result.summary||[result.marks[0].steps,result.marks.at(-1).steps]",
            "result.clip",
        )
        code = code.replace("climb_move", "adv_banner_2h_walk")
        return code.replace(
            " const result=await ev",
            " const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:90});fs.writeFileSync(process.env.OUT+'/room.jpg',Buffer.from(shot.data,'base64')); const result=await ev",
        )

    path = run(True, True, STAGE, False, edit)
    result = read(path / "result.json")
    assert len(result["samples"]) == len(cases)
    write(
        OUT / ("focus.json" if focused else "switch.json"),
        dict(folder=path.name, **result),
    )
    log(
        "Passed",
        len(cases),
        "selections,",
        len(result["heads"]),
        "head changes",
        path.name,
    )


def parity():
    def edit(code, probe, out):
        new = probe.replace(
            "[['climb_move',12],['run',6],['walk',3]]",
            "[['atk_sword_2h_front',42],['atk_spear_2h_jump',65]]",
        )
        # Walk to run is a continuous handoff. For a matched-history comparison,
        # use two unchanged full actions entered through the original controls.
        new = new.replace(
            "selectMotion(keys.get('chr_'+name));",
            "window.freeze=true;const box=$('combat794-actions');box.value='chr_'+name;box.dispatchEvent(new Event('change',{bubbles:true}));window.freeze=false;clock=0;yaw=.74;pitch=.025;zoom=.6;",
        )
        assert new != probe
        return code.replace(json.dumps(probe), json.dumps(new))

    pair = []
    for stage in [Before.STAGE, STAGE]:
        path = run(True, True, stage, False, edit)
        pair.append((path.name, read(path / "result.json")))
    (x, a), (y, b) = pair
    result = dict(
        control=x,
        trial=y,
        ticks=len(a["snapshots"]),
        geometry=a["snapshots"] == b["snapshots"],
        pixels=a["images"] == b["images"],
    )
    log("Control", result)
    write(OUT / "parity.json", result)
    assert result["geometry"]


def film():
    import motion798_film as movie

    movie.PLAN = [
        ("adv_sword_2h_walk", "大劍　拖地行走", 1.44, 0.92, -0.24),
        ("adv_axe_hammer_2h_run", "大槌　負重奔跑", 1.55, 0.94, -0.10),
        ("atk_axe_2h_sweep", "大斧　換握橫掃", 1.86, 1.02, 0.23),
        ("atk_axe_hammer_2h_whirlwind", "大槌　蓄力旋風斬", 1.96, 1.05, 0.1),
        ("adv_banner_2h_walk", "軍旗　持旗前進", 1.58, 1.00, 0.32),
        ("atk_banner_2h_whirlwind", "軍旗　蓄力瘋狂突刺", 1.95, 0.99, 0.60),
        ("adv_unarmed_run", "徒手　全速衝刺", 1.08, 0.88, 0.14),
        ("atk_unarmed_jump", "徒手　跳躍砸拳", 1.56, 1.22, 0.47),
        ("def_unarmed_block", "徒手　格擋受力", 1.02, 0.84, 0.12),
        ("adv_dagger_wand_1h_run", "短刃　全速衝刺", 1.19, 0.91, 0.16),
        ("atk_dagger_wand_1h_jump", "短刃　跳躍下劈", 1.72, 1.30, 0.51),
        ("def_sword_shield_guard_block", "劍盾　格擋受力", 1.24, 0.94, 0.24),
        ("hit_sword_shield_guard_front", "劍盾　正面受擊", 1.29, 0.95, 0.18),
        ("atk_sword_1h_charged_spin", "單手劍　蓄力迴旋斬", 1.69, 0.99, 0),
        ("atk_dual_jump", "雙持　長短劍跳斬", 1.69, 1.28, 0.49, "dagger", "sword"),
        ("atk_dual_flurry", "雙持　舞空輪斬", 1.94, 1.3, 0.66, "sword", "sword"),
    ]
    movie.film()


def work():
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    for action in os.environ.get("AGC_TESTS", "controls").split():
        log("Start", action)
        if action == "focus":
            controls(True)
        elif action == "controls":
            controls()
        elif action == "parity":
            parity()
        elif action == "film":
            film()
        else:
            bench.bench(action)
        log("Completed", action)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        work()
    else:
        try:
            monitor.watch()
        except BaseException:
            monitor.alert()
            raise
