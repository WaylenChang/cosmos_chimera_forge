"""Follow active pack meshes during a style swap, toggles and an interrupted search."""

import json
import motion567_stage as pouch
from motion429_preview import capture
from motion429_rig import require

OUT = pouch.OUT.with_name("motion573")
KEY = pouch.KEY
SWAP = """
const swaps=[];
function set573(id,value){
    const el=$(id);
    el.value=value;
    if(el.value!==value)throw Error('No option '+id+' '+value);
    el.dispatchEvent(new Event('change',{bubbles:true}));
}
function mode573(style){
    const slot=$('wardrobeSlot').value;
    set573('wardrobeSlot','pack');
    set573('wardrobeStyle',style);
    set573('wardrobeSlot',slot);
}
function probe573(){
    for(const op of ['alternate','off','original','hide','show','alternate','original']){
        const retired=Object.values(v.kit567||{}).map(m=>{
            const r={m,mat:0,geo:0};
            m.geometry.addEventListener('dispose',()=>r.geo++);
            m.material.addEventListener('dispose',()=>r.mat++);
            return r;
        });
        if(op==='hide'||op==='show')set573('studioProp',op==='hide'?'off':'auto');
        else mode573(op);
        fixed.render();
        const mounted=v.meshes.filter(e=>e.mesh.userData.wardrobeSlot==='pack'&&_NAMES_.includes(e.mesh.userData.name||e.mesh.name)&&e.mesh.visible).length;
        swaps.push({op,t:clock,mounted,kit:Object.keys(v.kit567||{}),style:v.style567,retired:retired.map(({m,geo,mat})=>[!!m.parent,geo,mat])});
    }
}
""".replace("_NAMES_", json.dumps(pouch.tools.HIDDEN))


def camera(js, style):
    s = pouch.camera(js)
    s = s.replace("const keys=new Map", SWAP + "const keys=new Map")
    if style == "alternate":
        s = s.replace(
            "const s=$('clipSelect');", "mode573('alternate');const s=$('clipSelect');"
        )
    else:
        s = s.replace(
            "if(picks.has(j))draw(j);", "if(picks.has(j))draw(j);if(j===30)probe573();"
        )
    s = s.replace("return {clip,frames", "return {clip,frames,swaps")
    s = s.replace(
        "0,6,9,10,13,18,23,28,31,35,43,48,50,51,n-1",
        "8,9,10,12,17,24,30,32,37,45,49,50,51",
    )
    a = s.index("       const center=")
    b = s.index("       eye.lookAt", a)
    return (
        s[:a]
        + """
       const center=v.kit567?new THREE.Vector3().setFromMatrixPosition(v.kit567.bag.matrixWorld):at('RightMiddleProximal');
       const radius=row<2?.395:.19,x=radius*canvas.width/canvas.height;
       const eye=new THREE.OrthographicCamera(-x,x,radius,-radius,row<2?.01:2.7,4.1);
       eye.position.set(...[[-2.2,.38,-1.4],[-1.26,1,2],[-.86,2.45,1.31],[-2.75,.12,.73]][row]).normalize().multiplyScalar(3).add(center);
"""
        + s[b:].replace(
            "(side||['Front','Side'][row])", "['Rear','Front','Top','Right'][row]"
        )
    )


def main():
    for style in ["alternate", "original"]:
        root = OUT / style
        root.mkdir(exist_ok=True, parents=True)
        (root / "trial.json").write_text(json.dumps([dict(clip=KEY, trial=True)]))
        path = root / "views" / (KEY + ".json")
        if not path.exists():
            capture(
                KEY,
                root=root,
                stage=pouch.STAGE,
                manifest=pouch.META,
                transform=lambda js, style=style: camera(js, style),
            )
        pouch.report(root, style)
    records = json.loads(path.read_bytes())["swaps"]
    print(records, flush=True)
    (OUT / "swaps.json").write_text(json.dumps(records, indent=2))
    require(len(records) == 7, "swaps")
    for r in records:
        op = r["op"]
        want = "original" if op == "show" else op
        on = op not in ("off", "hide")
        require(
            (r["mounted"] == (8 if op == "hide" else 0))
            and sorted(r["kit"]) == (["bag", "lid"] if on else [])
            and (not on or r["style"] == want)
            and abs(r["t"] - 1) < 1e-5,
            "visibility",
        )
        require(all(row == [False, 1, 1] for row in r["retired"]), "release")


if __name__ == "__main__":
    main()
