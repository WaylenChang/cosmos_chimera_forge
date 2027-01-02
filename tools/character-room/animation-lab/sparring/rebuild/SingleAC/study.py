"""Time-sample silent, public motion references for local inspection only."""
import requests,bs4,io,concurrent.futures as cf
from pathlib import Path
from PIL import Image,ImageSequence
D=Path('../../../../../.local/rebuild40/SingleAC/study')
D.mkdir(exist_ok=True)
pages=["https://tenor.com/view/superhero-landing-shang-chi-simu-liu-avengers-doomsday-slamming-down-on-one-knee-and-a-fist-gif-15415964423860345309","https://tenor.com/view/deadpool-film-superhero-landing-gina-carano-angel-dust-bad-for-knees-superhero-landing-deadpool-gina-carano-angel-dust-gif-9229610868331760585","https://tenor.com/view/high-hurdle-track-and-field-high-jump-athlete-feat-gif-14265954","https://tenor.com/view/jump-back-flip-jumping-flip-balancing-gif-14796998","https://tenor.com/view/box-jump-jump-gif-11868844","https://tenor.com/view/jump-back-flip-jumping-flip-balancing-gif-14796998","https://tenor.com/view/j-fear-box-jump-gif-24629220","https://tenor.com/view/figure-skater-spin-figure-skating-entry-gif-11668410","https://tenor.com/view/spinning-evgeni-plushenko-international-olympic-committee250days-rotating-twirling-gif-19162855"]
def sample(url):
    r=requests.get(url,timeout=8);r.raise_for_status()
    gif=bs4.BeautifulSoup(r.content,'html.parser').select_one('meta[property="og:image"]')['content']
    f=requests.get(gif,timeout=15);f.raise_for_status()
    v=Image.open(io.BytesIO(f.content));n=v.n_frames
    step=max(n/12,1);thumb=Image.new('RGB',(6*170,2*144))
    ts=0;times=[]
    for i,frame in enumerate(ImageSequence.Iterator(v)):
        j=round(i/step)
        if j<12 and i==round(j*step):
            small=frame.convert('RGB');small.thumbnail((170,144));thumb.paste(small,(j%6*170,j//6*144));times.append(ts)
        ts+=frame.info.get('duration',0)
    tag=url.split('-')[-1];thumb.save(D/(tag+'.jpg'));print(tag,n,ts,times,flush=True)
with cf.ThreadPoolExecutor(4) as ex:
    for w in cf.as_completed([ex.submit(sample,u) for u in dict.fromkeys(pages)]):
        if w.exception():print(str(w.exception())[:100])

