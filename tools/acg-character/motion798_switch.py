"""Check the mounted action controls and exercise weapon changes with one browser."""

import sys
import json
from motion797_stage import OUT, STAGE, read, write
from measure328 import run


def check(full):
    rows = read(OUT / "trial.json")
    if not full:
        rows = [
            r
            for r in rows
            if r["clip"]
            in [
                "chr_atk_dual_cross",
                "chr_atk_dual_flurry",
                "chr_atk_dual_spin",
                "chr_atk_sword_shield_guard_charged_spin",
                "chr_adv_sword_2h_roll",
                "chr_atk_sword_2h_roll",
                "chr_adv_axe_1h_run",
                "chr_atk_axe_1h_dash",
                "chr_adv_revolver_1h_line_roll",
                "chr_atk_blowgun_shot_roll",
                "chr_adv_dual_jump",
                "chr_atk_dual_jump",
                "chr_adv_bow_line_roll",
                "chr_atk_bow_line_roll",
                "chr_atk_harpoon_reel_roll",
                "chr_atk_sword_shield_guard_jump",
                "chr_atk_bow_line_jump",
                "chr_atk_sword_2h_whirlwind_loop",
            ]
        ]
    probe = """(()=>{
      const v=views[0], actions=$('combat794-actions'), controls=['actions','right','left','main'];
      const fixed=window.playback96;fixed.stop();cancelAnimationFrame(frame);
      const choose=(c,name)=>{
        const o=$('combat794-'+c);o.value=name;if(o.value!==name)throw Error('Missing '+name);
        o.dispatchEvent(new Event('change',{bubbles:true}));
      };
      const mount=()=>Object.fromEntries(controls.map(c=>{const o=$('combat794-'+c),box=o.getBoundingClientRect();return [c,[box.x,box.y,box.width,box.height,o.value]]}));
      const guide=$('combat794-target');guide.checked=true;guide.onchange();
      if(!views[0].forward794?.visible)throw Error('Forward axis');
      guide.checked=false;guide.onchange();
      const samples=[];
      for(const row of ROWS){
        window.freeze=true;
        try{choose('actions',row.clip)}finally{window.freeze=false}
        fixed.pump(1000);while(fixed.due())fixed.pump(1000);fixed.render();
        const actor=views[0],kit=actor['kit'+row.camera];
        if(actor.clip.name!==row.clip||actions.value!==row.clip||!(row.camera===446?actor.bow446:kit?.[row.held]))throw Error('Wrong action/prop '+JSON.stringify([row,actor.clip.name,actions.value,actor.studioPropId]));
        const multi=Object.keys(actor).filter(x=>/^kit[0-9]+$/.test(x)&&actor[x]);
        if(multi.length!==(row.camera===446?0:1))throw Error('Stale kits '+multi);
        const s={name:actor.clip.name,equipment:kit?Object.keys(kit):['bow'],visible:mount()};
        if(row.clip==='chr_atk_dual_cross'){
           s.pairs=0;
           for(const l of $('combat794-left').options)for(const r of $('combat794-right').options){
             choose('left',l.value);choose('right',r.value);
             for(const hand of ['left','right']){
               const item=actor.kit613[hand];
               if(!item.visible||item.parent!==actor.bones.get(hand==='left'?'LeftHand':'RightHand'))throw Error('detached');
             }
             s.pairs++;
           }
           choose('right','twin');choose('left','twin');
        }
        if(row.clip==='chr_atk_sword_shield_guard_jump'){
          for(const o of $('combat794-main').options){
            choose('main',o.value);
            if(!actor.kit560.shield||!actor.kit560.sword)throw Error('missing shield');
          }
          choose('main','sword');
        }
        samples.push(s);
      }
      const control=$('clipSelect'),idle=[...asset.actualClips].find(([,c])=>c.name==='chr_idle');
      control.value=idle[0];control.dispatchEvent(new Event('change',{bubbles:true}));
      fixed.pump(1000);while(fixed.due())fixed.pump(1000);fixed.render();
      if(views[0].clip.name!=='chr_idle'||views[0].studioProp)throw Error('idle restore');
      return {clip:'chr_idle',samples,total:actions.options.length-1};
    })()""".replace("ROWS", json.dumps(rows))

    def edit(code, original, folder):
        code = code.replace(json.dumps(original), json.dumps(probe)).replace(
            "result.summary||[result.marks[0].steps,result.marks.at(-1).steps]",
            "result.clip",
        )
        code = code.replace("gait=climb_move", "gait=atk_sword_2h_front").replace(
            "'chr_climb_move'", "'chr_atk_sword_2h_front'"
        )
        snap = """const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:85});fs.writeFileSync(process.env.OUT+'/room.jpg',Buffer.from(shot.data,'base64'));"""
        return code.replace(" const result=await ev", snap + " const result=await ev")

    folder = run(True, True, STAGE, False, edit)
    result = read(folder / "result.json")
    assert len(result["samples"]) == len(rows)
    assert all(s["visible"]["actions"][2] > 0 for s in result["samples"])
    assert (
        next(s for s in result["samples"] if s["name"] == "chr_atk_dual_cross")["pairs"]
        == 49
    )
    result["folder"] = folder.name
    write(OUT / ("switch.json" if full else "smoke.json"), result)
    print(folder, result["samples"][0])


if __name__ == "__main__":
    check("--full" in sys.argv)
