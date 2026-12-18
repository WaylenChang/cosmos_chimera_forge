from urllib.parse import urlparse
from pathlib import Path as P
import json,shutil
here=P(__file__).resolve().parents[1]/'Art/_incoming/current/pass39'
r=here.parent/'pass36'
root=r.parents[3];show=r/'show'
roles=['roen','amemori_sumiha','yeh_chengxi']
def resources():
 result={'/'+s:root/s for s in ['vendor/three.min.js','vendor/GLTFLoader.js','catalog.js','character-style05.js']}
 for folder in (r.parent/'pass30/show/media',r.parent/'pass31/show/media'):
  result.update({'/media/'+p.name:p for p in folder.glob('*.glb')})
 for k in roles:
  result['/pose/'+k+'.json']=(r if (r/k/'grip.json').exists() else r.parent/'pass31')/k/'grip.json'
  result['/handles/'+k+'.json']=r/k/'handles.json'
 result['/thumb.js']=r/'roen/thumb.js'
 result['/refine.js']=r/'roen/refine.js'
 result['/rig.js']=show/'rig.js'
 for role in roles:
  result['/'+role+'.js']=r/role/'fix.js'
  for suffix in ('','_LOD1'):
   name='chr_protagonist_'+role+suffix+'.glb'
   result['/'+role+suffix+'.glb']=(r.parent/'pass30')/role/'candidate'/name
 for role in ('roen','yeh_chengxi'):
  for suffix in ('','_LOD1'):
   file=here/role/'candidate'/('chr_protagonist_'+role+suffix+'.glb')
   result['/'+role+suffix+'.glb']=file
 for key,file in [('sync39.js','roen/sync.js'),('rain39.js','amemori_sumiha/fix39.js'),('yeh39.js','yeh_chengxi/fix39.js'),('cuff39.js','amemori_sumiha/cuff39.js')]:
  result['/'+key]=here/file if (here/file).is_file() or 'cuff' in key else r.parent/'pass37'/file
 for key in ('room.js','room.css','hair.js','try.js','fit.js','sources.json'):
  result['/'+key]=(root/'tools/character-room'/key if key in ('room.js','room.css','hair.js') else show/key)
 return result


def serve(handler, home=False):
 path=urlparse(handler.path).path
 if not (here/'enabled').exists() or not handler._is_loopback():return False
 if path=='/' and home:path='/character-skill-demo.html'
 files=resources()
 revision=getattr(handler.server,'room_revision',39)
 files.update(getattr(handler.server,'room_overrides',{}))
 if path=='/character-skill-demo.html':
  s=(root/'character-skill-demo.html').read_text(encoding='utf8')
  panel=(show/'panel.html').read_text(encoding='utf8').replace('CHIMERA　/　36',f'CHIMERA　/　{revision}')
  order=['fit','thumb','roen','amemori_sumiha','yeh_chengxi','refine','rig','try','sync39','rain39','yeh39','cuff39','hair','room']
  order[order.index('hair'):order.index('hair')]=getattr(handler.server,'room_layers', ['shoulder40'] if '/shoulder40.js' in files else [])
  scripts='<script>window.refine={};window.roleFix={};window.roleTune={}</script>'+''.join(f'<script src="/{k}.js"></script>' for k in order if '/'+k+'.js' in files)
  s=s.replace('</head>','<style>'+(show/'style.css').read_text(encoding='utf8')+'</style><link rel="stylesheet" href="/room.css"></head>').replace('</body>',panel+scripts+'</body>')
  mime='text/html'
 elif path=='/versions':
  s=json.dumps({k:revision for k in roles});mime='application/json'
 elif path=='/room.js' and revision!=39:
  mime='text/javascript'
  s=files[path].read_text(encoding='utf8')
  for token,count in [('motion39',2),('第 39 輪',2),('references(k)},39)',1)]:
   if s.count(token)!=count:raise RuntimeError(f'Unexpected room version hook: {token}')
   value=json.dumps(revision) if token.startswith('references') else str(revision)
   s=s.replace(token,token.replace('39',value))
 elif path in ['/character-viewer.js','/try.js','/rig.js','/fit.js']:
  mime='text/javascript'
  if path=='/character-viewer.js':
   s=(root/'character-viewer.js').read_text(encoding='utf8')
   changes=[
    ('const nextAsset = await inspectAsset(gltf);',"if(window.inFitting && selectedSubject==='chr_protagonist_roen') window.correctThumb(gltf); const nextAsset = await inspectAsset(gltf);"),
    ('    view.rawPose = snapshotPose(view);','    window.holdPose?.(view,u<1?duration:0); view.rawPose = snapshotPose(view);'),
    ('    } else seek(phase);','    } else seek(phase); window.holdPose?.(view, action.time);'),
    ('blendPose(view, asset.neutralPose,','blendPose(view, view.gripNeutral || asset.neutralPose,'),
    ('void initializeSources();','window.baseMotion=sampleMotion;'),
    ('renderer.render(view.scene,view.camera);','window.fitFrame?.(view,clock); renderer.render(view.scene,view.camera);'),
    ('clock += previousFrame ?', 'clock += window.freeze ? 0 : previousFrame ?'),
    ('function chooseVersion(key, force = false) {','function chooseVersion(key, force = false) { if(window.roomSource?.(key,force))return;'),
    ('localSources = candidates;', 'localSources = window.roomSources(candidates);'),
    ('function selectMotion(id) {','function selectMotion(id) { if(!window.choosingGear)window.leaveGear?.();'),
    ('view.request?.abort();','view.request?.abort(); view.hairDispose?.();')]
  elif path=='/try.js':
   s=files[path].read_text(encoding='utf8')
   changes=[
    ('第 36 輪',f'第 {revision} 輪'),(' selectMotion(key);',' window.choosingGear=true;try{selectMotion(key)}finally{window.choosingGear=false}'),
    ("if(!asset)return;","if(!asset||!window.inFitting)return;"),
    ("const k=$('hero').value;selectedSubject='chr_protagonist_'+k;","const k=$('hero').value;selectedSubject='chr_protagonist_'+k;window.enterRoom(k);"),
    ("if(!asset||k!==$('hero').value)return;","if(!asset||k!==$('hero').value||!window.inFitting)return;"),
    (" choose(current);\n}"," await choose(current);\n}"),
    ("$('info').textContent=title+'　/　'+desc;", "$('info').textContent=title;"),
    ("open().catch(fail);\n})();","window.openRoom=open;window.leaveGear=()=>{++seq;active=null;window.trial=null;closeUp=false};\n})();")]
  else:
   s=files[path].read_text(encoding='utf8')
   changes=[]
  for a,b in changes:
   if s.count(a)!=1:raise RuntimeError(f'Viewer hook missing or ambiguous: {a}')
   s=s.replace(a,b)
 elif path in files:
  f=files[path]
  if not f.is_file():handler.send_error(404);return True
  with f.open('rb') as src:
   handler.send_response(200)
   handler.send_header('Content-Type',{'glb':'model/gltf-binary','css':'text/css','json':'application/json'}.get(f.suffix[1:],'text/javascript'))
   handler.send_header('Content-Length',str(f.stat().st_size));handler.send_header('Cache-Control','no-store');handler.end_headers()
   shutil.copyfileobj(src,handler.wfile,1024*1024)
  return True
 else:return False
 data=s.encode()
 handler.send_response(200);handler.send_header('Content-Type',mime+'; charset=utf-8');handler.send_header('Content-Length',str(len(data)));handler.send_header('Cache-Control','no-store');handler.end_headers()
 handler.wfile.write(data)
 return True
