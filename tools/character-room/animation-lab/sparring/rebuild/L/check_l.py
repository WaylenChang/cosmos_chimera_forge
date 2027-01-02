"""Check all available local bytes against the frozen L review and its ancestry."""
from report_l import *

def file_list():
    menu=[HERE.parent/'compare.js',HERE.parent/'versions.js',HERE.parent/'G/check_g.py',
          ROOT/'tools/acg-character/check_poles_handoff.py']
    sources=[p for p in HERE.iterdir() if p.is_file() and p.suffix in {'.py','.js','.cjs','.md','.txt','.html'}]
    receipts=[D/f for f in ('index.html','plan.json','summary.json','focus.json','traces.json',
              'continuous.json','replay-links.json','locked.json','arm-screen.csv','frame-samples.csv',
              'all-clips.csv','paths.csv','review-1430.jpg','review-420.jpg','duel.csv','blades-K.json','blades-L.json')]
    receipts.extend(D/("duel-"+v+"-"+moment+".jpg") for v in ("K","L") for moment in ("prep","decision","touch"))
    receipts.extend(D/p['image'] for n in ['focus'] for p in read(D/(n+'.json')))
    for stem in read(D/'locked.json'):
        receipts.extend([BASE/'B'/(stem+'_pL.glb'), D/(stem+'.json'), D/(stem+'-solve.json'),
                         D/('mounted-'+stem+'.json'), D/(stem+'-join.jpg')])
    return sorted(sources+menu+receipts+[D/'before'/p.name for p in menu])

def bundle():
    archive=D/'L-review.zip'
    temp=archive.with_suffix('.partial')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for f in file_list():
            z.write(f,f.relative_to(ROOT).as_posix())
    check_archive('L',temp)
    temp.replace(archive)

def check_archive(letter,file,successor=None):
    with zipfile.ZipFile(file) as archive:
        names=archive.namelist()
        assert len(names)==len(set(names))
        if letter=='L':assert set(names)=={p.relative_to(ROOT).as_posix() for p in file_list()}
        for name in names:
            f=(ROOT/name).resolve()
            assert f.is_relative_to(ROOT)
            if successor and f.name in ('compare.js','versions.js','check_g.py','check_poles_handoff.py') and '/before/' not in name:
                f=D.parent/successor/'before'/f.name
            assert f.read_bytes()==archive.read(name),name
    print(letter,len(names),'exact files')

def main():
    if not __debug__:raise RuntimeError('Run checks without -O')
    for letter,successor in [('H','I'),('I','J'),('J','K'),('K','L')]:
        check_archive(letter,D.parent/letter/(letter+'-review.zip'),successor)
    for name in ['compare.js','versions.js']:
        assert (HERE.parent/name).read_bytes()==urlopen(URL+name,timeout=10).read()
    stats,_,_=verify()
    assert read(D/'summary.json')==stats
    if '--pack' in sys.argv:bundle()
    check_archive('L',D/'L-review.zip')
    print('L package, mounted banks, parents and live comparison match.')
if __name__=='__main__':main()
