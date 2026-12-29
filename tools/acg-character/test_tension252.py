"""Verify the actual transverse operator on unsupported, pinned and transition rows."""
from cloth252 import room,base,wasm97
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess


def check():
    with TemporaryDirectory(dir=room) as path:
        d=Path(path)
        for name,folder in [('reference',base),('candidate',room)]:
            subprocess.run([wasm97.BASE/'zig97/ziglang/zig.exe','cc','-target','wasm32-freestanding',
                '-nostdlib','-O3','-ffp-contract=off','-fno-builtin',
                '-Wl,--no-entry,--export=buffer,--export=tension,--strip-debug',
                '-o',d/(name+'.wasm'),folder/'weave.c'],check=True)
        subprocess.run(['node',Path(__file__).with_suffix('.cjs'),d],check=True)


if __name__=='__main__':
    check()
