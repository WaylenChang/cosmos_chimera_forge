"""Compare support mobility and local strain response on identical states."""
from assembly280 import kernel,base
from cloth278 import source,check
from tempfile import TemporaryDirectory
from pathlib import Path
import json,shutil

pressure='(1-dot(contact182[i],contact182[i]))'
strain='(length(sub(p[i],p[i-1]))/length(sub(pattern179[side][i],pattern179[side][i-1]))-1)'
options={'support':'(3*'+pressure+')','strain':'(3/(1+100*'+strain+'*'+strain+'))','binding':'(3.0*(i%W-(W-6))/5)'}


def run():
    with TemporaryDirectory(dir=base) as temp:
        root=Path(temp)
        shutil.copyfile(source/'survey.js',root/'survey.js')
        shutil.copyfile(source/'studio.js',root/'studio.js')
        for tag,names in [('impact246',['chr_mine_pick_60']),('bowShots',['chr_swim_move_25','chr_atk_bow_cone_11'])]:
            folder=root/tag
            folder.mkdir()
            shutil.copyfile(source/tag/'served.json',folder/'served.json')
            obj=json.loads((source/tag/'result.json').read_bytes())
            obj['results']=[s for s in obj['results'] if s['motion'] in names]
            assert len(obj['results'])==len(names)
            (folder/'result.json').write_text(json.dumps(obj))
        for mode,coeff in options.items():
            d=root/mode
            d.mkdir()
            (d/'studio.js').write_bytes(kernel(d,coeff).encode())
            for tag,count in [('impact246',1),('bowShots',2)]:
                check(d,root,tag,count,diagnostic=True)
                data=(d/'spread.json').read_bytes()
                for s in json.loads(data)['samples']:
                    rows=s['timings205']
                    print(mode,s['motion'],sum(s['after']),round(max(x['now'] for x in rows),3),[round(x['edge']['turn'],2) for x in rows],flush=True)
                (base/f'mobility282_{mode}_{tag}.json').write_bytes(data)


if __name__=='__main__':run()
