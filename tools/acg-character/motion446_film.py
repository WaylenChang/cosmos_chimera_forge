"""Render a silent 30 Hz review reel from mounted poses. One fresh entry per phase."""

import json
import subprocess
from PIL import Image
import numpy as np
import motion446_stage as room
import motion429_preview as preview
from motion446_window import session
from motion429_rig import require
from motion446_bow import detail, check

OUT = room.OUT / "film"
PATCH = """
       const X=(j%6)*1280+[0,462,920,920][row],Y=Math.floor(j/6)*720+[0,0,0,360][row];
       const W=side?360:458,H=side?356:720;
       ctx.fillStyle='#dce5e8';ctx.fillRect(X,Y,W,H);
       const sw=canvas.height*W/H;
       ctx.drawImage(canvas,(canvas.width-sw)/2,0,sw,canvas.height,X,Y,W,H);
       ctx.fillStyle='#14283d';ctx.fillRect(X,Y,W,34);
       ctx.fillStyle='#f2f6fa';ctx.font='bold 18px "Microsoft JhengHei",sans-serif';
       const title={chr_bow_notch:'搭箭',chr_bow_2h_draw:'拉弓',chr_bow_aim_idle:'瞄準',chr_bow_2h_release:'放箭'}[clip];
       const heading=['雨森    /    '+title+'    /    斜前方','側面    /    '+String(j+1).padStart(2,'0')+'  /  '+n,'左手    /    握弓','右手    /    控弦'][row];
       ctx.fillText(heading,X+14,Y+24);
     }
"""


def transform(js, view=detail):
    js = view(js)
    a = js.index(" const picks=")
    b = js.index(" const ctx=", a)
    js = (
        js[:a]
        + """ const picks=new Set(Array.from({length:n},(_,i)=>i));
 const sheet=document.createElement('canvas');sheet.width=1280*6;sheet.height=720*Math.ceil(n/6);
"""
        + js[b:]
    )
    a = js.index("       const X=cols.length")
    b = js.index("     cols.push(j);", a)
    return (
        (js[:a] + PATCH + js[b:])
        .replace(
            "[.65,0,3],[-3,0,0],[2,.65,1],[-2,.65,1]",
            "[-1.75,.25,3],[-3,0,0],[2,.65,1],[-2,.65,1]",
        )
        .replace("side?.158:1.31", "side?.162:1.24")
        .replace("focus.z+=.25;", "focus.z+=.27;focus.y-=.035;")
        .replace(
            "const cols=[];",
            "ctx.fillStyle='#152434';ctx.fillRect(0,0,sheet.width,sheet.height);const cols=[];",
        )
    )


def main():
    preview.run = session
    OUT.mkdir(exist_ok=True)
    (OUT / "trial.json").write_bytes((room.OUT / "trial.json").read_bytes())
    pieces = []
    for name in room.CLIPS:
        dest = OUT / "views" / (name + ".json")
        if not dest.is_file():
            preview.capture(
                name,
                root=OUT,
                stage=room.STAGE,
                manifest=room.META,
                transform=transform,
            )
        receipt = json.loads(dest.read_bytes())
        reference = json.loads((room.OUT / "views" / (name + ".json")).read_bytes())
        n = receipt["n"]
        require(
            receipt["cols"] == list(range(n))
            and len(receipt["frames"]) == n == reference["n"],
            "density",
        )
        (OUT / (name + ".npz")).write_bytes((room.OUT / (name + ".npz")).read_bytes())
        check(OUT, name)
        for u, v in zip(receipt["frames"], reference["frames"]):
            require(
                all(
                    np.allclose(u["joints"][k], v["joints"][k], atol=1e-6)
                    for k in v["joints"]
                ),
                "pose parity",
            )
        pieces.append((dest.with_suffix(".jpg"), n))
    require(sum(n for _, n in pieces) == 102, "duration")
    movie = OUT / "amemori-bow.mp4"
    encode(movie, pieces)


def encode(movie, pieces):
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-vf",
        "split=2[x][y];[x]setpts=PTS-STARTPTS[v1];[y]setpts=2*(PTS-STARTPTS)[v2];[v1][v2]concat=n=2:v=1:a=0,fps=30",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "medium",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "faststart",
        str(movie),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for path, n in pieces:
            with Image.open(path) as sheet:
                require(sheet.size == (7680, 720 * ((n + 5) // 6)), "sheet size")
                for i in range(n):
                    x, y = i % 6 * 1280, i // 6 * 720
                    frame = sheet.crop((x, y, x + 1280, y + 720))
                    if i == 6 and path.stem.endswith("release"):
                        frame.save(movie.parent / "release.jpg", quality=95)
                    pipe.stdin.write(frame.tobytes())
    require(pipe.returncode == 0, "encoder")
    subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,duration,width,height,nb_frames,avg_frame_rate",
            str(movie),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
