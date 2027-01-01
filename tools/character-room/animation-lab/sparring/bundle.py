"""Make local GLB bundles. No caches, reference footage or film-derived research takes."""
from rig import *
from zipfile import ZipFile,ZIP_DEFLATED
import csv,io
def bundle(name,groups):
    file=OUT/(name+'.zip')
    with ZipFile(file,'w',compression=ZIP_DEFLATED,compresslevel=2) as archive:
        listing=io.StringIO(newline='')
        writer=csv.writer(listing)
        writer.writerow(['pack','file','loadout','id','role','label','source','seconds','keys','support_variant'])
        for group in groups:
            folder=OUT/group;manifest=folder/'manifest.json'
            archive.write(manifest,group+'/manifest.json')
            for r in json.loads(manifest.read_bytes())['rows']:
                path=folder/(r['stem']+'.glb')
                assert sha(path)==r['sha256']
                archive.write(path,group+'/'+path.name)
                for role,c in r['clips'].items():
                    writer.writerow([group,path.name,r['label'],c['id'],role,c['label'],c['source'],round(c['duration'],5),c['frames'],c.get('refined','')])
        archive.writestr('index.csv',listing.getvalue().encode('utf-8-sig'))
        archive.write(HERE/'README.md','README.md')
    with ZipFile(file) as z:
        assert z.testzip() is None
        print(file.name,sum(k.endswith('.glb') for k in z.namelist()),file.stat().st_size,sha(file))
if __name__=='__main__':
    bundle('combat-AB',('A','B'))
    bundle('body-library',('library',))

