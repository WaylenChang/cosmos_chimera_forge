"""Switch and remount all reviewed prop groups on the 587, 594, 601 633, 638 and 641 controls."""

import json
import csv
from motion429_preview import capture
from motion558_prop import HIDDEN
import motion541_stage as feeding
import sys
import motion587_stage as prior
import motion594_stage as revised
import motion601_stage as sword
import motion633_stage as combined
import motion638_stage as complete
import motion641_stage as ledge
import motion667_stage as landing
import motion685_stage as arc
import motion698_stage as final
import motion705_stage as support
import motion707_stage as rolling
import motion715_stage as archery
import motion716_stage as weapons
import motion723_stage as target_review
import motion730_stage as recovery
import motion755_stage as firearms
import motion762_stage as heavy
from motion429_rig import require

STUDIES = {
    "587": (prior, "593", 73),
    "594": (revised, "598", 73),
    "601": (sword, "604", 75),
    "633": (combined, "634", 119),
    "638": (complete, "640", 119),
    "641": (ledge, "643", 119),
    "667": (landing, "669", 119),
    "685": (arc, "686", 119),
    "698": (final, "699", 119),
    "705": (support, "706", 119),
    "707": (rolling, "708", 119),
    "715": (archery, "718", 119),
    "716": (weapons, "719", 119),
    "723": (target_review, "724", 119),
    "730": (recovery, "734", 119),
    "755": (firearms, "759", 124),
    "762": (heavy, "761", 124),
    "764": (None, "766", 124),
    "772": (None, "774", 124),
    "785": (None, "787", 124),
}
parent, tag_out, count = STUDIES[sys.argv[1] if len(sys.argv) > 1 else "587"]
if parent is None:
    from importlib import import_module
    parent=import_module(f"motion{sys.argv[1]}_stage")
OUT = parent.OUT.with_name("motion" + tag_out)
SWITCH = """
 const proof=sheet.toDataURL('image/jpeg',.92);
 const switches=[];
 const groups=['chop431','gear433','dig441','bow446','shield457','fish458','kit466','kit468','kit469','kit470','kit476','kit484','kit496','kit499','kit501','kit508','kit510','kit516','kit518','kit529','kit530','kit532','kit541','kit542','kit546','kit547','kit548','kit560','kit567','kit572','kit579','kit582','kit585','kit586','kit587','kit601','kit605','kit606','kit609','kit612','kit613','kit615','kit618','kit619','kit622','kit623','kit627','kit628','kit633'];
 const allKeys=WATCH593;
 function change593(id,key){
    const audit=[];
    for(const g of groups){
      const kit=views[0][g];
      if(!kit)continue;
      const objects=new Set();
      if(g==='bow446'){for(const p of kit.parts)objects.add(p.mesh)}
      else if(g==='chop431'){for(const root of [kit.axe,kit.target])root.traverse(m=>{if(m.isMesh)objects.add(m)})}
      else if(g==='shield457')objects.add(kit);
      else for(const m of Object.values(kit))if(m?.geometry)objects.add(m);
      if(!objects.size)throw Error('empty kit '+g);
      for(const m of objects){
        if(!m?.geometry)continue;
        const probe={m,g,geometry:0,material:0};
        m.geometry.addEventListener('dispose',()=>probe.geometry++);
        m.material.addEventListener('dispose',()=>probe.material++);
        audit.push(probe);
      }
    }
    fixed.stop();window.freeze=true;
    try{
        const el=$(id);
        el.value=key;
        if(el.value!==key)throw Error('missing control '+id+' '+key);
        el.dispatchEvent(new Event('change',{bubbles:true}));
    }finally{window.freeze=false}
    const tick=5000+switches.length*100+(switches.some(r=>r.actual==='chr_backpack_open')?1000:0);
    fixed.pump(tick);
    while(fixed.due())fixed.pump(tick);
    if(views[0].clip.name==='chr_backpack_open'){
       for(let j=1;j<=30;j++){
          const step=tick+j*1000/30;
          fixed.pump(step);
          while(fixed.due())fixed.pump(step);
          fixed.render();
       }
       if(Math.abs(clock-1)>1e-5)throw Error('pocket time '+clock);
    }
    fixed.render();
    const c=views[0];
    const pocket=c.meshes.filter(e=>e.mesh.userData.wardrobeSlot==='pack'&&NAMES593.includes(e.mesh.userData.name||e.mesh.name)&&e.mesh.visible).length;
    if(pocket!==(c.clip.name==='chr_backpack_open'?0:8))throw Error('pack mount '+pocket+' '+c.clip.name);
    const components=groups.filter(g=>c[g]);
    const meshes=[];
    c.scene.traverseVisible(o=>{if(o.isMesh&&o.userData.prop431)meshes.push(o.name)});
    const removed=audit.map(({m,g,geometry,material})=>({parent:!!views[0].scene.getObjectById(m.id),name:m.name,g,geometry,material}));
    switches.push({pocket,time:clock,removed,id,key,actual:c.clip.name,mode:$('studioProp').value,components,partner:!!c.partner470,grip:c.gripClip,meshes});
 }
 for(const name of allKeys)change593('clipSelect',keys.get(name));
 for(const choice of ['off','auto','off','auto'])change593('studioProp',choice);
 change593('clipSelect',keys.get('chr_idle'));
"""


def main():
    OUT.mkdir(exist_ok=True)
    with (OUT.parent / "motion438/register.csv").open(encoding="utf-8-sig") as f:
        records = [
            r
            for r in csv.DictReader(f)
            if r["design"] not in ("none", "bare only", "bare field cast")
        ]
    records = [
        row
        for row in records
        if int(row["study"]) <= int(parent.OUT.name[6:])
        or row["clip"] == "chr_sup_war_banner_plant"
    ]
    if count == 124:
        for row in json.loads((firearms.OUT / "trial.json").read_bytes()):
            records.append(dict(clip=row["clip"], study=str(row["camera"])))
    groups = {
        "632": "kit627",
        "594": "kit586",
        "580": "kit567",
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
        if tag == "663":
            group = "gear433" if k == "chr_perfect_block" else "kit633"
        expected[k] = group
    require(
        "chr_sup_war_banner_plant" in expected
        and expected["chr_sup_war_banner_plant"] == "kit586",
        "banner owner",
    )
    keys = sorted(expected, key=lambda k: (k == "chr_item_use_other", expected[k], k))
    require(len(keys) == count and keys[-1] == "chr_item_use_other", "switch set")
    (OUT / "trial.json").write_text(
        json.dumps([dict(clip=k, trial=True) for k in keys])
    )

    def transform(js):
        js = feeding.camera(js).replace(
            "0,5,10,13,16,18,19,20,21,22,25,30,35,n-1", "15,17,18,19,20,21,22,23,25"
        )
        a = js.index("       const center=")
        b = js.index("       eye.lookAt", a)
        js = (
            js[:a]
            + """
       const center=new THREE.Vector3(-.214,.376,.515).applyMatrix4(v.clone.matrixWorld);
       const radius=row<2?.145:.075,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,2.85,3.19);
       eye.position.set(...[[-3,.1,-.4],[3,.3,-1],[-2.4,1.9,-.6],[1.6,-2,-.96]][row]).normalize().multiplyScalar(3).add(center);
"""
            + js[b:]
        )
        js = (
            js.replace(
                "(side||['Front','Side'][row])", "['Right','Left','High','Low'][row]"
            )
            .replace(
                " for(let j=0;j<n;j++){",
                "const released={geometry:0,material:0};let berry; for(let j=0;j<n;j++){",
            )
            .replace(
                "if(picks.has(j))draw(j);",
                """if(j===20){
          berry=v.kit541.berry;
          berry.geometry.addEventListener('dispose',()=>released.geometry++);
          berry.material.addEventListener('dispose',()=>released.material++);
        }
        if(j===21&&(!berry||berry.parent||released.geometry!==1||released.material!==1||v.kit541.berry||!v.kit541.stone))throw Error('delivery');
        if(picks.has(j))draw(j);""",
            )
        )
        return js.replace(
            "jpeg:sheet.toDataURL('image/jpeg',.92)", "jpeg:proof"
        ).replace(
            "return {clip,frames",
            SWITCH.replace("NAMES593", json.dumps(HIDDEN)).replace(
                "WATCH593", json.dumps(keys)
            )
            + "return {clip,frames,switches,released",
        )

    dest = OUT / "views/chr_item_use_other.json"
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
            any(
                m["parent"] or m["geometry"] != 1 or m["material"] != 1
                for m in x["removed"]
            )
            or x["actual"] != name
            or x["components"] != ([expected[name]] if active else [])
            or x["partner"] != (active and expected[name] == "kit470")
            or (active and x.get("grip") != name)
            or (not active and x["meshes"])
        ):
            problems.append(x)
    (OUT / "switches.json").write_text(
        json.dumps(dict(problems=problems, records=switches), indent=2)
    )
    pivot = next(
        i for i, s in enumerate(switches) if s["actual"] == "chr_sup_war_banner_plant"
    )
    require(
        switches[pivot]["meshes"] == ["Kit586banner"]
        and sum(x["g"] == "kit586" for x in switches[pivot + 1]["removed"]) == 1,
        "one active and retired banner",
    )
    print(
        len(problems),
        len(switches),
        sum(len(x["removed"]) for x in switches),
        problems[:2],
    )
    require(not problems, "switch or remount")


if __name__ == "__main__":
    main()
