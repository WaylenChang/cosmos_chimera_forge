"""Serve a separate review room with the selected 828C player and a fourth tab."""
import json
import shutil
import re
from urllib.parse import urlsplit

import amemori_release as release
from stage_astra22 import room
from verify_fit63 import ROOT

PORT = 19829
STAGE = release.BASE / 'animation-lab-828C'
LAB = ROOT / 'tools/character-room/animation-lab'
CACHE = ROOT / '.local/pose-lab'


def with_compact_icons(text, shared):
    """Reuse the 810F artwork in the shared room without replacing 828C playback."""
    # The pinned player has its own launch hooks, presets and mixer.
    regions = [
        (' const ranges=new Map', ' const ns='),
        (' const weapons=', ' // These generic IDs'),
        ('   box.dataset.grip=title;', '   if(!all.length){'),
        (' function pictogram(', '  const n=(equipment+', ' // The upper row shows the action'),
        (' const renderClips=', ' const renderClips=', " for(const id of ['walk','run']){"),
        ('   const full=', '   if(clip)label='),
        ("   const svg=entry.source.querySelector('svg');", '   const button=addIcon(bucket(entry.title)'),
        ('   // Presets use a representative', "   stack.setAttribute('d',"),
    ]
    for start, end, *alternate in regions:
        donor = alternate[0] if alternate else start
        for source, marker in ((text, start), (text, end), (shared, donor), (shared, end)):
            if source.count(marker) != 1:
                raise ValueError(f'Unexpected room icon boundary: {marker}')
        a, b = text.index(start), shared.index(donor)
        text = text[:a] + shared[b:shared.index(end, b)] + text[text.index(end, a):]
    return text


def controls():
    text = (release.DEST/'room.js').read_text(encoding='utf8')
    text = with_compact_icons(text, (LAB.parent/'room.js').read_text(encoding='utf8'))
    hooks = {
        # The extra 815 attacks combine travel with sweep_l, sweep_r or rise.
        "  if(id.startsWith('adv_'))return phase==='jump'?graphic('leap','start'):graphic('tumble','side');": """  if(id.startsWith('adv_')){
   if(phase==='idle')return graphic('idle','idle');
   if(phase==='watch')return graphic('guardAction','aim');
   if(phase==='sneak')return graphic('squat','walk');
   if(phase==='crouch')return graphic('squat','idle');
   const jump=/_jump(?:_|$)/.test(id);
   return graphic(jump?'leap':'tumble',phase==='jump'?'start':phase==='roll'?'left':phase);
  }
  if(id.startsWith('atk_')){
   if(phase==='rise')return graphic(id.endsWith('_sneak_rise')?'rush':'squat','front');
   const moving=id.match(/_(jump|roll)_(left|right|backward)$/);
   if(moving){
    const mark={left:'right',right:'left',backward:'front'}[moving[2]];
    return graphic(moving[1]==='jump'?'airStrike':'tumble',mark);
   }
  }""",
        "const direction={left:": "const direction={front:'向上撈擊',left:",
        'const mainTabs=[': """const animationLab=createAnimationLab();
 const mainTabs=[""",
        ' ];\n const sheets815': """  ['動畫測試實驗室','M9 3h6 M10 3v6L4 19q-1 2 2 2h12q3 0 2-2L14 9V3 M8 14h8 M11 17h1'],
 ];
 const sheets815""",
        'function activate(index){': '''function activate(index){
  animationLab.toggle(index===3,panels[3]);''',
        '  populateSequence(choices,available);': '''  populateSequence(choices,available);
  const combat=[];
  for(const [id,item] of choices){
   const w=weaponFor(id);
   if(item.internal || !(w || /^chr_(atk_|def_|hit_|wpn_|adv_|bow_|reload_|weapon_|moveset_|sup_war_banner|roll_dodge|crouch_block)/.test(id)))continue;
   combat.push({id,name:item.label,weapon:w?.label||'戰鬥通用',kind:actionKinds[actionKind(id)],mounted:available(item.key)});
  }
  animationLab.update(combat);'''
    }
    for old,new in hooks.items():
        if text.count(old) != 1:
            raise ValueError(old)
        text = text.replace(old,new)
    return text


def serve():
    release.verify()
    if release.VERSION != '828C':
        raise ValueError('Expected 828C')
    STAGE.mkdir(exist_ok=True)
    for name in ['studio.js',*[k for k in release.MANIFEST['inputs'] if k.endswith('.glb')]]:
        path = STAGE/name
        if not path.exists():
            path.hardlink_to(release.DEST/name)
        if not path.samefile(release.DEST/name):
            raise ValueError(name)
    runner = (release.DEST/'verify.cjs').read_text(encoding='utf8')
    (STAGE/'verify.cjs').write_text(runner.replace(':19828/',f':{PORT}/'),encoding='utf8')
    (STAGE/'stage.json').write_text(json.dumps(dict(port=PORT)),encoding='ascii')
    (STAGE/'room.js').write_text(controls(),encoding='utf8')
    sources = json.loads((LAB/'sources.json').read_bytes())
    youtube = {'yt_'+vid for vid in re.findall(r"link\('([a-zA-Z0-9_-]{11})", (LAB/'matches.js').read_text(encoding='utf8'))}
    with room(STAGE) as server:
        # A cold room opens several scripts on concurrent browser connections.
        server.socket.listen(64)
        class Lab(server.RequestHandlerClass):
            def end_headers(self):
                self.send_header('Cross-Origin-Opener-Policy','same-origin')
                self.send_header('Cross-Origin-Embedder-Policy','require-corp')
                super().end_headers()

            def do_GET(self):
                path = urlsplit(self.path).path
                if path == '/':
                    self.send_response(302)
                    self.send_header('Location',release.ENTRY + {'lab':'#animation-lab','wheel':'#animation-lab/chr_atk_dual_flurry'}.get(urlsplit(self.path).query,''))
                    self.end_headers()
                    return
                if path == '/local-youtube.json':
                    index = CACHE/'youtube'/'ready.json'
                    payload = index.read_bytes() if index.exists() else b'{}'
                    self.send_response(200)
                    self.send_header('Content-Type','application/json')
                    self.send_header('Content-Length',str(len(payload)))
                    self.send_header('Cache-Control','no-store')
                    self.end_headers()
                    self.wfile.write(payload)
                    return
                if path.startswith('/pairs/'):
                    key,_,ext = path[7:].rpartition('.')
                    if (key not in sources and key not in youtube) or ext not in ('mp4','json'):
                        return self.send_error(404)
                    target = CACHE/(key+'.'+ext)
                    if not target.is_file():
                        return self.send_error(404)
                    self.send_response(200)
                    self.send_header('Content-Type','application/json' if ext=='json' else 'video/mp4')
                    self.send_header('Content-Length',str(target.stat().st_size))
                    self.send_header('Cache-Control','no-cache')
                    self.end_headers()
                    with target.open('rb') as f:
                        shutil.copyfileobj(f,self.wfile)
                    return
                super().do_GET()

        server.RequestHandlerClass = Lab
        for name in release.MANIFEST['inputs']:
            if name.endswith(('.bin','.json')):
                server.room_overrides['/'+name] = release.DEST/name
        server.room_overrides['/room.js'] = STAGE/'room.js'
        server.room_layers.append('animation-lab')
        for name in ('animation-lab.js','animation-lab.css','sources.json','matches.js'):
            server.room_overrides['/'+('animation-sources.json' if name=='sources.json' else name)] = LAB/name
        server.room_layers.insert(-1,'matches')
        print(f'http://127.0.0.1:{PORT}/?lab',flush=True)
        server.serve_forever()


if __name__ == '__main__':
    serve()
