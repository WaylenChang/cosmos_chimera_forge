"""Read only public, silent visual examples. No media enters the bank."""
from pathlib import Path
import subprocess as sp,requests,re,concurrent.futures as cf,json
D=Path(__file__).resolve().parents[6]/'.local/rebuild40/SingleZ/study'
def review(pair):
    actor,key=pair
    url='https://www.leagueoflegends.com/en-us/champions/'+actor+'/'
    page=requests.get(url,timeout=12).text
    clips=re.findall(r'https://lol.dyn.riotcdn.net/[^" ]+?_'+key+r'1.mp4',page)
    if not clips:print(actor,'unavailable');return
    media=clips[0]
    r=requests.get(media,timeout=18);r.raise_for_status()
    f=D/(actor+'.mp4')
    f.write_bytes(r.content)
    print(actor,media,len(r.content),sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
    sp.run(['ffmpeg','-loglevel','error','-i',str(f),'-an','-vf','fps=2,scale=260:-2,tile=4x4','-frames:v','1','-q:v','3',str(f.with_suffix('.jpg'))],check=True)
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(review,[('garen','E'),('pantheon','E'),('riven','Q'),('akali','E')]))
