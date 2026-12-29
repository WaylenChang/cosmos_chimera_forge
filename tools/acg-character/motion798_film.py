"""Capture the new character from two fixed cameras, with the mounted room at every tick."""

import json
import subprocess
from pathlib import Path
from motion797_stage import REV, OUT, STAGE, read, write, META, m, URL, ENTRY
from measure328 import run

PLAN = [
    ("atk_sword_2h_whirlwind", "大劍　起勢・雙轉・重擊", 2.03, 1.04, 0),
    ("atk_axe_hammer_2h_whirlwind", "重錘　起勢・雙轉・重擊", 1.88, 1.02, 0),
    ("atk_dual_flurry", "空中迴轉亂舞　跳起・輪轉・落地斬", 1.76, 1.36, 0.68),
    ("atk_dual_cross", "雙持　同步 X 字斬", 1.66, 1.21, 0.32, "sword", "sword"),
    ("atk_dual_spin", "雙持　蓄力迴旋斬", 1.67, 1.02, 0, "axe", "sword"),
    ("atk_sword_shield_guard_charged_spin", "劍盾　蓄力迴旋斬", 1.88, 1.06, 0),
    ("adv_dual_jump", "雙持　持武跳躍", 1.43, 1.1, 0.35),
    ("atk_dual_jump", "雙持　空中連斬", 1.52, 1.18, 0.35),
    ("adv_sword_2h_run", "大劍　持武奔跑", 1.33, 1.01, 0.25),
    ("atk_sword_2h_dash", "大劍　奔跑攻擊", 1.82, 1.18, 0.35),
    ("adv_axe_1h_roll", "斧盾　持武翻滾", 1.92, 1.08, 0.22),
    ("atk_axe_1h_roll", "斧盾　翻滾攻擊", 2.00, 1.08, 0.22),
    ("atk_bow_line_roll", "弓　翻滾射擊", 1.99, 1.08, 0.22),
]


def film():
    assert (OUT / "verified.json").is_file()
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    shots = []
    for suffix, title, radius, y, z, *pair in PLAN:
        spec = dict(
            rows["chr_" + suffix],
            title=title,
            revision=REV,
            radius=radius,
            height=y,
            depth=z,
        )
        if pair:
            spec.update(right=pair[0], left=pair[1])
        shots.append(spec)
    script = Path(__file__).with_suffix(".js").read_text("utf8")

    def edit(code, probe, folder):
        head = (
            code[: code.index(" const result=await ev")]
            .replace("gait=climb_move", "gait=atk_sword_2h_front")
            .replace("'chr_climb_move'", "'chr_atk_sword_2h_front'")
        )
        tail = code[code.index(" }finally{ws.close()") :]
        mid = """
 const batch=PLAN798,source=SOURCE798;
 const receipt=[],dir=process.env.OUT;
 for(const row of batch){
  const res=await ev(source.replace('ROW798',JSON.stringify(row)));
  if(res.clip!==row.clip||res.imgs.length!==row.frames)throw Error('Partial output');
  const bytes=Buffer.concat(res.imgs.map(s=>Buffer.from(s,'base64')));
  const enc=require('node:child_process').spawnSync('ffmpeg',['-v','error','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','16','-pix_fmt','yuv420p',dir+'/'+row.clip+'.mp4'],{input:bytes,windowsHide:true,timeout:40000});
  if(enc.status!==0)throw Error(String(enc.stderr));
  res.shots.forEach((b,i)=>fs.writeFileSync(dir+'/'+row.clip+'-palm'+i+'.jpg',Buffer.from(b,'base64')));
  receipt.push({clip:row.clip,n:res.imgs.length,frames:res.shots.length});
  fs.writeFileSync(dir+'/result.json',JSON.stringify(receipt));
  console.log(row.clip,res.imgs.length);
 }
""".replace("PLAN798", json.dumps(shots)).replace("SOURCE798", json.dumps(script))
        return head + mid + "}" + tail

    folder = run(True, True, STAGE, False, edit)
    result = read(folder / "result.json")
    assert [r["clip"] for r in result] == [r["clip"] for r in shots]
    (folder / "inputs.txt").write_text(
        "".join("file '" + s["clip"] + ".mp4'\n" for s in shots)
    )
    target = OUT / f"Amemori-{REV}-final.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "concat",
            "-safe",
            "1",
            "-i",
            "inputs.txt",
            "-c",
            "copy",
            "-movflags",
            "+faststart",
            str(target),
        ],
        cwd=folder,
        check=True,
    )
    data = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(target)]
        )
    )
    (stream,) = data["streams"]
    assert stream["codec_type"] == "video" and int(stream["nb_frames"]) == sum(
        s["frames"] for s in shots
    )
    write(
        OUT / "film-final.json",
        dict(
            folder=folder.name,
            frames=stream["nb_frames"],
            seconds=stream["duration"],
            sha256=m.digest(target),
            shots=shots,
        ),
    )
    print(target, folder, stream["nb_frames"], stream["duration"])


if __name__ == "__main__":
    film()
