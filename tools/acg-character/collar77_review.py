"""Write a local contact sheet from verified room captures."""
import sys, json
from check_collar77 import check, BASE, ROLES

name = sys.argv[1]
check(name, 'review')
root = BASE / name
page = ['''<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<title>三角色｜無背帶試衣</title>
<style>
body{max-width:1360px;margin:auto;background:#14171c;color:#eee;font:16px system-ui;padding:2rem}
a{color:#ffc56f}h2{margin-top:3em;border-top:1px solid #555;padding-top:1em}
section{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
img{width:100%;display:block;background:#21252b}summary{cursor:pointer;padding:1em 0}
@media(max-width:740px){section{grid-template-columns:repeat(2,1fr)}}
</style><h1>三角色｜無背帶試衣</h1>
<p>設定圖保留原有裝備。試衣圖已卸背包。點圖可看原尺寸。設定圖遮住的衣緣只能推估。</p>''']
port = json.loads((root/'stage.json').read_bytes())['port']
def line(title, paths):
    page.append(f'<h4>{title}</h4><section>')
    for path in paths:
        if not (root / path).is_file():
            raise FileNotFoundError(path)
        page.append(f'<a href="{path}"><img loading="lazy" alt="{title}" src="{path}"></a>')
    page.append('</section>')
for r in ROLES:
    code = 'chr_protagonist_' + r
    url = f'http://127.0.0.1:{port}/character-skill-demo.html?character={code}&amp;version=local:{code}:astra_fit'
    page.append(f'<h2><a href="{url}">{r} ↗</a></h2>')
    line('設定圖', [f'../../{r}/refs/{code}_01_portrait_{k}.png' for k in ('front','3quarter','side','back')])
    for style, label in [('original','原色'),('alternate','替換色')]:
        def images(ids, clip=92, folder='review'):
            return [f'{folder}/{r}-{style}-{clip}-{i}.jpg' for i in ids]
        page.append(f'<details {"open" if style=="original" else ""}><summary>{label}</summary>')
        line('修正前｜正面、斜面、肩後、背面', images([32,33,39,36],folder='../collar77v/review' if name.startswith('fit78') else '../collar77base2/review'))
        line('展臂｜正面、斜面、背面、後領',images([40,41,44,47]))
        line('合穿｜正面、斜面、肩後、背面',images([32,33,39,36]))
        line('合穿｜兩側、俯視、領襟',images([34,35,37,38]))
        for i, title in ([(16,'內襯'),(8,'上衣')] if r=='roen' else [(16 if r.startswith('amemori') else 8,'內層')])+[(24,'外層')]:
            line(title,images([i,i+1,i+4,i+7]))
        gait=range(4)
        if name.startswith('fit78'):
            line('拾取｜領口與後頸',images([4,5,7,8],94))
            line('潛行｜領口與後頸',images([4,5,7,8],122))
            gait=range(0,12,3)
        line('走路取樣',images(gait,137))
        line('跑步取樣',images(gait,120))
        page.append('</details>')
(root/'review.html').write_text(''.join(page)+'</html>',encoding='utf8')
