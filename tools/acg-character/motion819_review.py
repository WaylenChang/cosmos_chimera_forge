"""Record bounded playback using the maintained 812 recorder and 816 watchdog."""

from motion819_stage import STAGE, TAG, OUT, HOME, verify, patch, src, read
import motion814_probe as probe
import motion816_review as review
import sys, os, json, subprocess


def run(name):
    script = probe.CHECK.read_text("utf8")
    assert probe.digest(probe.CHECK).startswith("49f06e47")
    script = src.once(script, "811|812[a-z]?", "819[a-z]?")
    script = src.once(script, "home,'motion812',tag", "home,'motion819',tag")
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in ("GAIT812", "SHOTS812", "TRACE812", "PARITY812", "CONTROL816", "WIDE816")
    }
    preset = name
    if name == "shots":
        views = probe.CHECK.with_name("motion816_views.cjs").read_text("utf8")
        # Keep original Actions, Combo, heartbeat and interruption assertions.
        views = (
            views[: views.index(" if(!control&&")]
            + """
   const camera = label=>ev("Array.from(document.querySelectorAll('button')).find(x=>x.textContent.trim()==="+JSON.stringify(label)+")?.click()");
   await take('adv_sword_2h_idle',12,true,true);
   await take('def_sword_2h_guard',19,true,true);
   await take('def_sword_2h_block',12,true,true);
   await take('def_sword_2h_parry',13,true,true);
   await camera("背面");
   await take('def_sword_2h_parry',16,false,true);
   await take('def_sword_2h_block',14,true,true);
   await camera("側面");
   await take('def_sword_2h_guard',24,true,true);
   await camera("斜側面");
   await take('def_sword_2h_block',15,true,true);
   await take('adv_sword_2h_run',17,true,true);
   await camera("正面圖");
   await take('def_axe_hammer_2h_guard',20,true,true);
   await take('def_axe_hammer_2h_block',12,true,true);
   await take('def_axe_2h_block',12,true,true);
   await take('def_banner_2h_guard',21,true,true);
   await take('def_spear_2h_parry',12,true,true);
   await take('def_staff_2h_block',12,true,true);
   await take('def_scythe_parry',12,true,true);
   await take('def_sniper_2h_line_block',13,true,true);
   await take('def_cannon_2h_arc_guard',19,true,true);
   await take('def_marksman_2h_line_block',14,true,true);
   await take('def_sword_shield_guard_block',15,true,true);
"""
            + views[views.index(" const all=steps") :]
        )
        if TAG != "819":
            views = src.once(
                views,
                "rows.push({name,local,same:",
                """let transfer=null;
     if(v.sequenceMix?.relay819){
       const obj=v.studioProp;
       const bones=Object.fromEntries([...v.bones.entries()].map(([key,b])=>[key,b.quaternion.toArray()]));
       transfer={from:v.sequenceMix.old.getClip().name,bones,origin:obj.position.toArray(),rot:obj.quaternion.toArray(),
        hip:v.bones.get('Hips')?.position.toArray(),span:v.sequenceMix.span};
     }
     rows.push({name,local,transfer,same:""",
            )
            views = src.once(
                views,
                "await take('adv_sword_2h_run',17,true,true);",
                """await take('adv_sword_2h_run',17,true,true);
   await take('def_sword_2h_block',5,true,true);
   await take('def_sword_2h_block',8,false,true);
   await take('adv_sword_2h_walk',14,true,true);
   await take('def_sword_2h_guard',13,true,true);
   await take('adv_axe_hammer_2h_walk',13,true,true);""",
            )
        script = src.once(
            script,
            "  if(preset)await ev",
            "  {const module={};"
            + views
            + ";return await module.exports({ev,send,save,out})}\n  if(preset)await ev",
        )
        preset = ""
    if name == "walk":
        preset = ""
    before = set(OUT.glob("check-*"))
    subprocess.run(
        ["node", "-e", script, "819", TAG, preset, "726"],
        cwd=probe.HERE,
        check=True,
        timeout=210,
        env=env,
    )
    (folder,) = set(OUT.glob("check-*")) - before
    assert not read(folder / "errors.json")
    return folder


if __name__ == "__main__":
    batch = os.environ.get("BATCH819", "live")
    dest = OUT / batch
    mon = review.monitor
    mon.OUT, mon.LOG, mon.__file__ = dest, dest / "review.log", __file__
    with patch.multiple(
        review,
        STAGE=STAGE,
        TAG=TAG,
        OUT=OUT,
        HOME=HOME,
        batch=batch,
        dest=dest,
        verify=verify,
        run=run,
    ):
        if "--worker" in sys.argv:
            review.worker()
        else:
            assert sys.argv[1:]
            dest.mkdir(exist_ok=False)
            os.environ["TASK816"] = json.dumps(sys.argv[1:])
            try:
                mon.watch()
            except BaseException:
                mon.alert()
                raise
