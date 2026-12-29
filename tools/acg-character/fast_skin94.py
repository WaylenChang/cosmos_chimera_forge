"""Build a sibling of the Silk 92 acceleration study with exact skin reuse."""
import re
from pathlib import Path
from hashlib import sha256
from fast_room import BASE, ROOMS, build
from fit_release import ROLES
from shutil import copyfile


def accelerate(text):
    def patch(before, after):
        nonlocal text
        if text.count(before) != 1:
            raise ValueError(before)
        text = text.replace(before, after)

    patch("    rest.set(p.array);normal.set(g.attributes.normal.array);\n    for",
          """    rest.set(p.array);normal.set(g.attributes.normal.array);
    const ids=groups94(piece),pose={};
    for""")
    patch("""     const f=skin(piece,i);
     if(Math.abs(f.determinant())<1e-9)throw Error('Singular skin '+m.name);""",
          """     const group=ids[i],f=group.forward;
     if(group.pose!==pose){
      f.copy(skin(piece,i));
      if(Math.abs(f.determinant())<1e-9)throw Error('Singular skin '+m.name);
      group.inverse.copy(f).invert();
      group.pose=pose;
     }""")
    patch("     u.applyMatrix4(f.invert());\n     p.setXYZ", "     u.applyMatrix4(group.inverse);\n     p.setXYZ")
    text, count = re.subn(r'([\w.]+)\.computeVertexNormals\(\)', r'normals94(\1)', text)
    if count != 37:
        raise ValueError(count)
    patch('(()=>{\n // Keep the sealed', Path(__file__).with_name('room_skin94.js').read_text() + '\n(()=>{\n // Keep the sealed')
    return text


if __name__ == '__main__':
    name, pin = ROOMS[92]
    source = BASE / name
    raw = (source / 'studio.js').read_bytes()
    if sha256(raw).hexdigest() != pin:
        raise ValueError('Player drift')
    player = accelerate(build(raw.decode()))
    dest = BASE / 'rain82perf94'
    dest.mkdir(exist_ok=True)
    for role in ROLES:
        file = source / (role + '.glb')
        target = dest / file.name
        if not target.exists():
            copyfile(file, target)
        if sha256(file.read_bytes()).digest() != sha256(target.read_bytes()).digest():
            raise ValueError(role)
    (dest / 'studio.js').write_bytes(player.encode())
    (dest / 'stage.json').write_text('{"port":18895}')
    for file in ('verify.cjs','probe.js','contact.js'):
        (dest / file).write_bytes((source / file).read_bytes().replace(b'18893/', b'18895/'))
