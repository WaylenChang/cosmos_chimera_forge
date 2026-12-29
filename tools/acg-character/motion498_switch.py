"""Switch and remount all reviewed prop groups on the original 496 controls."""

import json
import csv
from motion429_preview import capture
import motion496_stage as parent
from motion429_rig import require

OUT = parent.OUT.with_name("motion498")
SWITCH = """
 const switches=[];
 const groups=['chop431','gear433','dig441','bow446','shield457','fish458','kit466','kit468','kit469','kit470','kit476','kit484','kit496'];
 const allKeys=WATCH498;
 function change498(id,key){
    fixed.stop();window.freeze=true;
    try{
        const el=$(id);
        el.value=key;
        if(el.value!==key)throw Error('missing control '+id+' '+key);
        el.dispatchEvent(new Event('change',{bubbles:true}));
    }finally{window.freeze=false}
    const tick=5000+switches.length*100;
    fixed.pump(tick);
    while(fixed.due())fixed.pump(tick);
    fixed.render();
    const c=views[0];
    const components=groups.filter(g=>c[g]);
    const meshes=[];
    c.scene.traverseVisible(o=>{if(o.isMesh&&o.userData.prop431)meshes.push(o.name)});
    switches.push({id,key,actual:c.clip.name,mode:$('studioProp').value,components,partner:!!c.partner470,grip:c.gripClip,meshes});
 }
 for(const name of allKeys)change498('clipSelect',keys.get(name));
 for(const choice of ['off','auto','off','auto'])change498('studioProp',choice);
 change498('clipSelect',keys.get('chr_idle'));
"""


def main():
    OUT.mkdir(exist_ok=True)
    with (OUT.parent / "motion438/register.csv").open(encoding="utf-8-sig") as f:
        records = [
            r for r in csv.DictReader(f) if r["design"] not in ("none", "bare only")
        ]
    groups = {
        "441": "dig441",
        "446": "bow446",
        "450": "bow446",
        "452": "gear433",
        "457": "shield457",
        "458": "fish458",
    }
    expected = {}
    for r in records:
        k = r["clip"]
        tag = r["study"]
        group = groups.get(tag, "kit" + tag)
        if tag == "438":
            group = "chop431" if k == "chr_gather_chop" else "gear433"
        expected[k] = group
    keys = sorted(expected, key=lambda k: (k == "chr_mine_pick", expected[k], k))
    require(len(keys) == 30 and keys[-1] == "chr_mine_pick", "switch set")
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in keys])
    )

    def transform(js):
        return js.replace(
            "return {clip,frames",
            SWITCH.replace("WATCH498", json.dumps(keys))
            + "return {clip,frames,switches",
        )

    dest = OUT / "views/chr_mine_pick.json"
    if not dest.exists():
        capture(
            keys[-1],
            root=OUT,
            stage=parent.STAGE,
            manifest=parent.META,
            transform=transform,
        )
    switches = json.loads(dest.read_bytes())["switches"]
    require(len(switches) == len(keys) + 5, "switch count")
    problems = []
    for name, x in zip(keys + [keys[-1]] * 4 + ["chr_idle"], switches, strict=True):
        active = x["mode"] != "off" and name != "chr_idle"
        if (
            x["actual"] != name
            or x["components"] != ([expected[name]] if active else [])
            or x["partner"] != (active and expected[name] == "kit470")
            or (active and x.get("grip") != name)
            or (not active and x["meshes"])
        ):
            problems.append(x)
    (OUT / "switches.json").write_text(
        json.dumps(dict(problems=problems, records=switches), indent=2)
    )
    print(len(problems), len(switches), problems[:1])
    require(not problems, "switch or remount")


if __name__ == "__main__":
    main()
