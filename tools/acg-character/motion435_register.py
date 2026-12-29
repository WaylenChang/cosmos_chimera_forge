"""Generate a searchable, local-only action register with separate review dimensions."""

import csv
import json
from html import escape
from urllib.parse import urlencode
from collections import Counter
import motion435_stage as trial
from motion429_rig import require

ROOT = trial.OUT.parent
ART = ROOT.parent
SRC = ART / "motion429"
HANDS = ART / "motion432"


def read(p):
    return json.loads(p.read_bytes())


def link(path, label):
    return '<a href="' + escape(path) + '">' + escape(label) + "</a>"


def rowdata():
    with (SRC / "all-actions.csv").open(encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    candidates = {r["clip"]: r for r in read(HANDS / "trial.json")}
    require(
        len(candidates) == 93
        and len({r["clip"] for r in records}) == len(records) == 213,
        "scope changed",
    )
    require(read(HANDS / "skin/summary.json")["samples"] == 930, "sample evidence")
    for row in records:
        k = row["clip"]
        before = row["batch"] == "428"
        item = dict(
            clip=k,
            task=row["task"],
            batch=row["batch"],
            route=row["route"],
            mode=row["hand_by_mode"],
            source=row["source"],
            trace=row["original_take"],
            license=row["license"],
            reference=row["reference"],
            study="pending",
            observed="none",
            design="none",
            local_visual="open",
            dressed="open",
            game="open",
            notes="",
            preview="",
            image="",
        )
        if k in candidates:
            require((HANDS / "skin/views" / (k + ".jpg")).is_file(), k)
            item.update(
                study="432",
                design="bare only",
                local_visual="sampled",
                notes="空手五指與前臂已看過，待穿衣複核",
                image="../motion432/skin/views/" + k + ".jpg",
            )
            if candidates[k]["group"] == "fist":
                item["notes"] = "空拳已看過，指根有局部摺疊。拳刃另做"
            if k in ("chr_command_overload", "chr_pet_xs"):
                item["notes"] = "校正肘軸後掌向改變，需核對作用方向"
            if k in ("chr_emote_greet", "chr_emote_no", "chr_ledge_climb_up"):
                item["notes"] = "深屈肘有局部折疊，待穿衣與目標複核"
            if k in ("chr_ledge_hang", "chr_vault_obstacle"):
                item["notes"] = "手掌與實際支撐物接觸待核對"
            if k == "chr_dodge_miss":
                item["notes"] = "右臂局部單步轉角大，需連續重播"
        elif k == "chr_gather_chop":
            item.update(
                study="435",
                observed="partial skeleton + axe markers",
                design="new full body",
                local_visual="sampled",
                dressed="review",
                reference="../motion430/video/README.md",
                image="chop/views/" + k + ".jpg",
                notes="立木第 23 步接觸。右腕、手套、落腳再驗",
            )
        elif k == "chr_perfect_block":
            item.update(
                study="433",
                observed="partial segments + shield markers",
                design="one_hand_shield only",
                local_visual="sampled",
                dressed="revise",
                reference="../motion431/video/README.md",
                image="../motion433/views/" + k + ".jpg",
                notes="劍盾第 6 幀前送。手套拇指突起與盾面遮眼，其他武器模式另做",
            )
        elif k == "chr_gather_dig":
            item.update(
                study="434",
                observed="partial skeleton + spade markers",
                reference="../motion434/README.md",
                notes="341 幀實拍，深彎遮蔽，需重建雙臂與握持",
            )
        elif row["reference_status"] == "partial arms only":
            item.update(
                observed="partial arms only", notes="只有局部手臂，需補拍攝視角"
            )
        elif before:
            item["notes"] = "持具或情境待確認，舊姿勢不當新來源"
        else:
            item["notes"] = "待取得對應影片骨架"
        if item["design"] != "none":
            item["preview"] = (
                trial.URL + trial.ENTRY + "&" + urlencode(dict(gait=k[4:]))
            )
        yield item


def write():
    items = list(rowdata())
    with (ROOT / "register.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(items[0]))
        writer.writeheader()
        writer.writerows(items)
    rows = []
    for r in sorted(
        items,
        key=lambda r: (
            {"435": 0, "433": 1, "434": 2, "432": 3}.get(r["study"], 4),
            r["batch"] == "428",
            r["clip"],
        ),
    ):
        k = r["clip"]
        links = []
        if r["preview"]:
            links.append(link(r["preview"], "試播"))
        if r["image"]:
            links.append(link(r["image"], "檢視圖"))
        if r["observed"].startswith("partial") and r["reference"].startswith(".."):
            links.append(link(r["reference"], "觀測"))
        category = "既有" if r["batch"] == "428" else "擴充"
        route = {
            "free": "空手",
            "conditional": "情境",
            "shared fist / katar": "拳法共用",
            "held": "持具",
        }[r["route"]]
        desc = r["source"]
        label = (
            "來源待追溯"
            if category == "既有"
            else "別名待查"
            if r["trace"] == "alias_unresolved"
            else "有同名紀錄"
        )
        rows.append(
            f"""<tr data-group="{category} {route} {r["study"]}"><td><b>{escape(r["task"])}</b><small>{k}</small><td>{r["batch"]} · {route}<td>{escape(desc)}<small>{label}</small><td>{escape(r["notes"])}<small>{escape(r["mode"])}</small><td>{"　".join(links)}</tr>"""
        )
    page = (
        """<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>雨森 428 · 動作擴充紀錄</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>body{margin:3vw auto;width:min(1320px,94vw);font:16px/1.6 system-ui;background:#f5f7fa;color:#1a2c40}a{color:#07625f;text-underline-offset:3px}header,small{display:block;color:#51677c}h1{margin:.2em 0}nav{display:flex;flex-wrap:wrap;gap:20px;padding:1em 0}input,select{padding:9px;background:white;border:1px solid #b4c2cc;border-radius:5px;color:inherit;font:inherit}section{background:#152f43;color:white;padding:1em 1.3em;border-radius:9px}table{border-collapse:collapse;width:100%;font-size:14px;background:white}td,th{padding:.9em;vertical-align:top;border-bottom:1px solid #dde5ee;text-align:left}th{background:#dae5ef}td:nth-child(3){max-width:26em}td:nth-child(4){max-width:24em}td:last-child{min-width:110px}div{overflow:auto}b{font-weight:650}output{margin:auto 0}</style>
<header>AGC　／　雨森 428　／　動作來源與試播</header><h1>213 筆動作紀錄</h1>
<section>既有 158 段　·　擴充 51 段與 4 段替代轉向　·　93 段已看手臂與手指抽樣　·　2 段持具已試播<br>既有動作可追到匯出版本，原始錄製與授權仍需個別確認。穿衣擷取完成後仍須目視驗收。遊戲端尚未採用。</section>
<nav><a href="../motion432/capture/status.html">432 穿衣擷取進度</a><a href="../motion430/capture/status.html">430 對照進度</a><a href="../motion429/index.html">來源總表</a><a href="register.csv">下載逐段明細</a><a href="contact/reverse.jpg">伐木背側檢查</a></nav>
<nav><input id="q" placeholder="查動作、來源或武器" aria-label="篩選"><select id="scope" aria-label="類別"><option value="">全部</option><option>既有</option><option>擴充</option><option>空手</option><option>持具</option><option>情境</option><option>拳法共用</option><option value="pending">未試作</option></select><output id="count"></output></nav>
<div><table><thead><tr><th>名稱與識別碼<th>批次<th>骨架來源紀錄<th>審查與待辦<th>本機證據</thead><tbody>"""
        + "".join(rows)
        + """</tbody></table></div>
<script>const field=document.querySelector('#q'),scope=document.querySelector('#scope');function apply(){let n=0;for(const r of document.querySelectorAll('tbody tr')){r.hidden=!r.dataset.group.includes(scope.value)||!r.textContent.toLowerCase().includes(field.value.trim().toLowerCase());if(!r.hidden)n++}document.querySelector('#count').textContent=n+' / 213'}scope.onchange=field.oninput=apply;apply()</script></html>"""
    )
    (ROOT / "index.html").write_text(page, encoding="utf8")
    print(Counter(r["study"] for r in items))


if __name__ == "__main__":
    write()
