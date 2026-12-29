"""Record bounded playback using the maintained 812 recorder and 816 watchdog."""

from motion817_stage import STAGE, TAG, OUT, HOME, verify, patch, src, read
import motion814_probe as probe
import motion816_review as review
import sys, os, json, subprocess


def run(name):
    script = probe.CHECK.read_text("utf8")
    assert probe.digest(probe.CHECK).startswith("49f06e47")
    script = src.once(script, "811|812[a-z]?", "817[a-z]?")
    script = src.once(script, "home,'motion812',tag", "home,'motion817',tag")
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
   await take('adv_sword_2h_walk',22,true,true);
   await take('adv_sword_2h_run',15,true,true);
   await take('adv_spear_2h_run',22,true,true);
   await take('adv_banner_2h_roll_right',15,true,true);
   await take('adv_banner_2h_roll_right',24,false,true);
   await take('adv_banner_2h_roll_right',27,false,true);
   await take('atk_banner_2h_jump',24,true,true);
   await take('atk_banner_2h_jump',25,false,true);
   await take('adv_sword_shield_guard_roll_right',30,true,true);
   await take('adv_sword_shield_guard_roll_right',33,false,true);
   await take('def_sword_shield_guard_block',15,true,true);
   await take('def_sword_2h_parry',15,true,true);
   await take('adv_axe_hammer_2h_idle',21,true,true);
   await take('adv_axe_hammer_2h_run',17,true,true);
   await take('adv_axe_hammer_2h_idle',18);
   await take('atk_axe_hammer_2h_sweep_l',12,true,true);
   await take('atk_axe_hammer_2h_sweep_l',30,false,true);
   await take('atk_axe_hammer_2h_sweep_l',35,false,true);
   await take('atk_axe_hammer_2h_sweep_l',54,false,true);
   await take('adv_axe_2h_walk',25,true,true);
   await take('adv_axe_2h_run',17,true,true);
   await take('adv_axe_2h_idle',18);
   await take('atk_axe_2h_front',35,true,true);
   await take('atk_axe_2h_front',43,false,true);
   await take('atk_axe_2h_front',46,false,true);
   await take('atk_axe_2h_front',50,false,true);
   await take('atk_axe_2h_front',56,false,true);
   await take('def_sniper_2h_line_block',13,true,true);
   await take('def_ranged_arc_l_block',8,true,true);
   await take('def_ranged_arc_l_block',13,false,true);
   await take('def_harpoon_reel_guard',14,true,true);
   await take('adv_bow_line_walk',22,true,true);
   await take('adv_sniper_2h_line_run',25,true,true);
   await take('adv_unarmed_run',12);
   await take('atk_unarmed_fist_dash',13,true,true);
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
        ["node", "-e", script, "817", TAG, preset, "726"],
        cwd=probe.HERE,
        check=True,
        timeout=210,
        env=env,
    )
    (folder,) = set(OUT.glob("check-*")) - before
    assert not read(folder / "errors.json")
    return folder


if __name__ == "__main__":
    batch = os.environ.get("BATCH817", "live")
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
