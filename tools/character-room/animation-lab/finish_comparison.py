"""Watch the inference guard and publish only after both models finish."""
import html
import json
import subprocess
import time
import traceback
from pathlib import Path
from compare_methods import CACHE, main

HERE = Path(__file__).resolve().parent


def page(state, report=None, terminal=False):
    meta = '' if terminal else '<meta http-equiv="refresh" content="5">'
    content = f"""<!doctype html><html lang="zh-Hant"><meta charset="utf-8">{meta}
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>動畫實驗室 · 六種方法</title>
<style>body{{background:#101a26;color:#e4eef7;max-width:850px;margin:7vh auto;padding:20px;font:16px/1.65 sans-serif}}a,b{{color:#80e6d0}}td,th{{padding:7px 10px;border-bottom:1px solid #345;text-align:right}}th:first-child,td:first-child{{text-align:left}}table{{width:100%}}div{{overflow:auto}}</style>
<b>動畫測試實驗室　／　{time.strftime('%H:%M:%S')}</b><h1>六種骨架捕捉方法</h1>
<p>{html.escape(state)}</p>"""
    if report:
        content += '<div><table><tr><th>方法</th><th>可讀格</th><th>人工標點命中</th><th>手腕近握柄</th><th>疑似跳點</th></tr>'
        for code, stats in report['summary'].items():
            content += f"<tr><td>{code}　{report['labels'][code]}</td>"
            for name in ['whole', 'marks', 'grip', 'jumps']:
                n, total = stats[name]
                content += f'<td>{n}/{total}</td>'
            content += '</tr>'
        content += """</table></div><p>9 段影片中排除 1 段內容重複的短版，統計 8 段。人工標點是近似位置，未區分左右側。跳點只計入前後都看得到的關節，數值低也可能是漏抓。</p>"""
    elif not terminal:
        content += '<p>每 5 秒更新。完成後會自動檢查影片、時間軸與關節資料。</p>'
    content += '<a href="http://127.0.0.1:19829/?wheel">開啟舞空輪斬</a>　<a href="methods.log">推論紀錄</a>　<a href="compare.log">驗證紀錄</a></html>'
    path = CACHE / 'method-progress.html'
    tmp = path.with_suffix('.html.tmp')
    tmp.write_text(content, encoding='utf8')
    tmp.replace(path)


def finish():
    deadline = time.monotonic() + 1200
    while True:
        state = (CACHE / 'methods-status.txt').read_text(encoding='utf-8-sig').strip()
        if 'FAILED' in state or time.monotonic() >= deadline:
            raise RuntimeError(state)
        if '18/18 Complete' in state:
            break
        page('模型推論中　' + state)
        time.sleep(4)
    page('模型推論完成，正在計算共識、光流並驗證資料。')
    main()
    subprocess.run(['node', str(HERE / 'check.cjs'), str(CACHE / 'rows.json'), '--all-methods'],
                   check=True, timeout=90)
    report = json.loads((CACHE / 'comparison-report.json').read_bytes())
    page('9 段比較已完成並通過資料檢查。已開啟的實驗室請重新整理。', report, True)


if __name__ == '__main__':
    try:
        finish()
    except Exception:
        traceback.print_exc()
        page('比較中斷，請查看 compare.err 和 methods.err。', terminal=True)
        raise
