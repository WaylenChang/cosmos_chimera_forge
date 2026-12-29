"""Render a matched walk/run input sequence on the mounted fitting rigs."""

import subprocess
from unittest.mock import patch
import trace427
import stage427
from measure328 import read

VIEWS = """
     const canvas=renderer.domElement, width=canvas.width,height=canvas.height;
     const focus=new THREE.Vector3().setFromMatrixPosition(v.bones.get('Hips').matrixWorld);
     focus.y+=.16;
     const w=.55,h=w*height/width;
     const eye=new THREE.OrthographicCamera(-w,w,h,-h,.01,12);
     renderer.setScissorTest(false);
     renderer.setViewport(0,0,width,height);
     renderer.clear();
     const undo=[], mouth=asset.limitMouth&&prepareMouthDraw(v);
     try{
      for(const entry of v.meshes){
       const restore=prepareMorphDraw(entry);
       if(restore)undo.push(restore);
      }
      v.clone.traverseVisible(style416);
      eye.position.set(-1.15,-.11,3).add(focus);
      eye.lookAt(focus);eye.updateMatrixWorld();
      renderer.render(v.scene,eye);
      const shot=document.createElement('canvas');shot.width=568;shot.height=664;
      const ctx=shot.getContext('2d');
      ctx.fillStyle='#cddcdb';ctx.fillRect(0,0,568,664);
      ctx.drawImage(canvas,0,0,568,664);
      ctx.fillStyle='#182c34';ctx.fillRect(0,0,568,44);
      ctx.fillStyle='#f7fcfb';ctx.font='bold 20px Arial';
      ctx.fillText(location.port==='19238'?'426':'427',21,29);
      ctx.fillStyle='#bfe9dd';ctx.font='bold 18px Microsoft JhengHei';
      ctx.fillText(name==='run'?'跑步':'走路',88,28);
      ctx.textAlign='right';ctx.font='16px Consolas';ctx.fillText(String(snapshots.length-1).padStart(3,'0'),549,28);
      images.push(shot.toDataURL('image/png'));
     }finally{
      for(const restore of undo)restore();
      if(mouth)mouth();
     }
"""


def movie(folder1, folder2):
    for folder in [folder1, folder2]:
        shots = sorted(folder.glob("*.png"))
        assert len(shots) == 133
        assert [int(p.name.split("_")[0]) for p in shots] == list(range(133))
        frames = folder / "sequence.txt"
        frames.write_text(
            "".join("file '" + p.name + "'\nduration 0.033333333333\n" for p in shots)
        )
    path = folder2 / "walk-run.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-n",
            "-f",
            "concat",
            "-safe",
            "0",
            "-r",
            "30",
            "-i",
            folder1 / "sequence.txt",
            "-f",
            "concat",
            "-safe",
            "0",
            "-r",
            "30",
            "-i",
            folder2 / "sequence.txt",
            "-filter_complex",
            "hstack=inputs=2",
            "-vcodec",
            "libx264",
            "-crf",
            "16",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            path,
        ],
        check=True,
    )
    print(path)


if __name__ == "__main__":
    import sys

    with patch.object(trace427, "VIEWS", VIEWS):
        folders = [stage427.release.BASE / f for f in sys.argv[1:]]
        for room in [stage427.base, stage427][len(folders) :]:
            folders.append(trace427.capture(room, True, True, all_frames=True))
        a, b = [read(f, "result")["snapshots"] for f in folders]
        assert [(x["clip"], x["j"]) for x in a] == [(x["clip"], x["j"]) for x in b]
        assert (
            len(set(x["actor"] for x in b)) == 1
            and len(set(x["actor"] for x in a)) == 7
        )
        assert all(
            b[i]["bones"] == b[i - 1]["bones"]
            and b[i]["clock"] == b[i - 1]["clock"]
            and b[i]["panels"] == b[i - 1]["panels"]
            for i in range(1, len(b))
            if b[i]["j"] == 0
        )
        movie(*folders)
