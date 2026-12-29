"""Capture the new character from two fixed cameras, with the mounted room at every tick."""

import json
import subprocess
from pathlib import Path
from motion794_stage import OUT, STAGE, read, write, META, m, URL, ENTRY
from measure328 import run

PLAN = [
    ("sword_2h_front", "大劍縱劈", 1.4, 1.19, 0.27),
    ("axe_hammer_2h_front", "重錘落地", 1.42, 1.19, 0.26),
    ("sword_2h_sweep", "雙手橫掃", 1.45, 0.89, 0.13),
    ("sword_2h_whirlwind", "旋風斬　起勢・連轉・收尾", 1.53, 0.99, 0),
    ("dual_cross", "交錯雙斬　單手劍 × 短刃", 1.23, 0.94, 0.18, "sword", "dagger"),
    ("dual_spin", "迴旋雙斬　手斧 × 單手劍", 1.36, 0.93, 0, "axe", "sword"),
    ("dual_flurry", "雙持亂舞　八連擊", 1.14, 0.91, 0.2),
    ("sword_shield_guard_jump", "劍盾跳躍斬", 1.51, 1.24, 0.42),
    ("axe_1h_dash", "斧盾衝刺斬", 1.32, 0.97, 0.58),
    ("bow_line_jump", "跳躍射擊", 1.44, 1.14, 0.38),
]


def film():
    assert "Worker exited successfully" in (OUT / "review.log").read_text("utf8")
    m.room.verify(STAGE, True, read(META), URL, ENTRY)
    rows = {r["clip"]: r for r in read(OUT / "trial.json")}
    shots = []
    for suffix, title, radius, y, z, *pair in PLAN:
        spec = dict(
            rows["chr_atk_" + suffix],
            title=title,
            radius=radius * 1.115,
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
 const batch=PLAN796,source=SOURCE796;
 const receipt=[],dir=process.env.OUT;
 for(const row of batch){
  const res=await ev(source.replace('ROW796',JSON.stringify(row)));
  if(res.clip!==row.clip||res.imgs.length!==row.frames)throw Error('Partial output');
  const bytes=Buffer.concat(res.imgs.map(s=>Buffer.from(s,'base64')));
  const enc=require('node:child_process').spawnSync('ffmpeg',['-v','error','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','pipe:0','-an','-c:v','libx264','-threads','4','-preset','fast','-crf','16','-pix_fmt','yuv420p',dir+'/'+row.clip+'.mp4'],{input:bytes,windowsHide:true,timeout:40000});
  if(enc.status!==0)throw Error(String(enc.stderr));
  res.shots.forEach((b,i)=>fs.writeFileSync(dir+'/'+row.clip+'-palm'+i+'.jpg',Buffer.from(b,'base64')));
  receipt.push({clip:row.clip,n:res.imgs.length,frames:res.shots.length});
  fs.writeFileSync(dir+'/result.json',JSON.stringify(receipt));
  console.log(row.clip,res.imgs.length);
 }
""".replace("PLAN796", json.dumps(shots)).replace("SOURCE796", json.dumps(script))
        return head + mid + "}" + tail

    folder = run(True, True, STAGE, False, edit)
    result = read(folder / "result.json")
    assert [r["clip"] for r in result] == [r["clip"] for r in shots]
    (folder / "inputs.txt").write_text(
        "".join("file '" + s["clip"] + ".mp4'\n" for s in shots)
    )
    target = OUT / "Amemori-796-final.mp4"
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
