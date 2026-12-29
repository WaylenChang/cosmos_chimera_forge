"""Record bounded playback using the maintained 812 recorder and 816 watchdog."""

from motion818_stage import STAGE, TAG, OUT, HOME, verify, patch, src, read
import motion814_probe as probe
import motion816_review as review
import sys, os, json, subprocess


def run(name):
    script = probe.CHECK.read_text("utf8")
    assert probe.digest(probe.CHECK).startswith("49f06e47")
    script = src.once(script, "811|812[a-z]?", "818[a-z]?")
    script = src.once(script, "home,'motion812',tag", "home,'motion818',tag")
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
   await camera("側面");
   await take('adv_sword_2h_walk',15,true,true);
   await take('adv_sword_2h_run',17,true,true);
   await take('adv_sword_2h_sneak',15,true,true);
   await take('adv_axe_hammer_2h_run',17,true,true);
   await take('adv_dagger_wand_1h_run',15,true,true);
   await camera("斜側面");
   await take('adv_sword_2h_run',25,true,true);
   await take('adv_dagger_wand_1h_run',23,true,true);
   await camera("正面圖");
   await take('adv_sword_2h_run',18,true,true);
   await take('atk_sword_2h_dash',24,true,true);
   await take('adv_axe_hammer_2h_idle',21,true,true);
   await take('adv_axe_hammer_2h_run',25,true,true);
   await take('adv_axe_2h_run',17,true,true);
   await take('def_sword_2h_block',14,true,true);
   await take('def_axe_hammer_2h_block',14,true,true);
   await take('def_axe_2h_parry',14,true,true);
   await take('def_banner_2h_parry',14,true,true);
   await take('def_sword_1h_block',14,true,true);
   await take('def_dual_parry',14,true,true);
   await take('def_dagger_wand_1h_block',14,true,true);
   await take('def_sniper_2h_line_block',13,true,true);
   await take('def_cannon_2h_arc_guard',19,true,true);
   await take('def_harpoon_reel_block',13,true,true);
   await take('adv_axe_hammer_2h_idle',18);
   await take('atk_axe_hammer_2h_sweep_l',12,true,true);
   await take('atk_axe_hammer_2h_sweep_l',35,false,true);
   await take('atk_axe_hammer_2h_sweep_l',54,false,true);
   await take('adv_axe_2h_idle',18);
   await take('atk_axe_2h_front',43,true,true);
   await take('atk_axe_2h_front',50,false,true);
   await take('atk_axe_2h_front',56,false,true);
"""
            + views[views.index(" const all=steps") :]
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
        ["node", "-e", script, "818", TAG, preset, "726"],
        cwd=probe.HERE,
        check=True,
        timeout=210,
        env=env,
    )
    (folder,) = set(OUT.glob("check-*")) - before
    assert not read(folder / "errors.json")
    return folder


if __name__ == "__main__":
    batch = os.environ.get("BATCH818", "live")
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
