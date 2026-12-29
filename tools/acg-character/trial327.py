from cloth326 import *
import amemori_release326 as server
trial=root/'cloth327'
port=19135
def stage():
    trial.mkdir()
    for f in source.iterdir():
        if f.suffix in ('.bin','.glb','.wasm','.c') or f.name=='original.json':
            os.link(f,trial/f.name)
    (trial/'stage.json').write_text(json.dumps(dict(port=port)))
    (trial/'verify.cjs').write_text((source/'verify.cjs').read_text(encoding='utf8').replace('19134/',str(port)+'/'),encoding='utf8')
    code=(source/'studio.js').read_text(encoding='utf8')
    code=old.change(code,' function spread321(panels){',Path('relax327.js').read_text()+'\n function spread321(panels){')
    code=old.change(code,'  spread321(panels);','  spread321(panels);\n  for(const s of panels)relax327(s);')
    (trial/'studio.js').write_bytes(code.encode())
if __name__=='__main__':
    if sys.argv[1]=='serve':
        stage()
        server.DEST=trial
        server.serve()
    else:replay(trial,port,sys.argv[1],[int(i) for i in sys.argv[2:]])
