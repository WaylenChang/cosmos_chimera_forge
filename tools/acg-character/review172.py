"""Build a matched shell and lining report for the actual rendered triangles."""
from cloth172 import room, base
from cloth170 import room as original
from normal171 import measure
from review167 import main, load
from replay161 import replay
import base64


def report(room=room, base=base, original=original, old_key="compression", new_key="contact"):
    main(room, original, old_key, new_key)
    replay(room, True, room / "lift/result.json", "surface166.cjs")
    page = room/"review.html"
    html = page.read_text(encoding="utf8")
    table = """<h2>袖布內外層</h2>
<p>十個相同姿勢，每版 179,200 個外層三角形。依模型索引計算布面法線，將三個頂點的內外層位移平均後投影到法線上。投影反向與內襯三角形翻轉是不同問題。此處的厚度為局部估計，未做全布面自交檢查。</p>
<table><tr><th>版本</th><th>投影反向</th><th>低於配對距離一半<br>含反向</th><th>內外對應面方向相反</th><th>實際網格最大面積偏差</th></tr>"""
    for d in (original,base,room):
        rows=load(d/"surface","normal.json")
        assert sum(r["triangles"] for r in rows)==179200
        table+=f"<tr><td>{d.name[-3:]}</td>"
        for key in ("reversedFaces","thinFaces","opposedNormals"):
            table+=f"<td>{sum(r[key] for r in rows):,}</td>"
        peak=max(abs(r["areaPct"]) for r in rows)
        table+=f"<td>{peak:.2f}%</td></tr>"
    table+="</table><p>上方連續測試沿用舊版對角線量法，與此表的模型三角形量法分開比較。</p>"
    table+="<h2>拾取第 6 步 · 左上臂與內襯</h2>"
    for d in (base,room):
        sample=load(d/"lift","result.json")["results"][0]
        assert sample["motion"]=="chr_interact_pickup_6"
        table+=f"<b>{d.name[-3:]}</b><section>"
        for shot in sample["pictures"]:
            table+=f'<img alt="拾取第 6 步" src="{shot}">'
        table+="</section>"
    html=html.replace("</article>", "</article>"+table,1)
    page.write_text(html,encoding="utf8")
    for folder in ("surface","lift"):
        for sample in load(room/folder,"result.json")["results"]:
            for i,pic in enumerate(sample["pictures"]):
                (room/folder/f"{sample['motion']}{i}.jpg").write_bytes(base64.b64decode(pic.split(",")[1]))


if __name__=="__main__":
    report()
