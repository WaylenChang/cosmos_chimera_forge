"""Place the 803 family and action filters together in the original action panel."""

import socket
import shutil
from motion803_stage import (
    STAGE,
    OUT,
    PORT,
    REV,
    META,
    m,
    read,
    write,
    once,
    ENTRY,
    URL,
)

PANEL = """
  // The shared range picker moves its options into distance groups on mount.
  // Keep these four action categories together, visible before opening any fold.
  function attach803(){
    const panel=$('clipButtons39');
    if(!panel)return;
    if(strip794.parentNode!==panel)panel.prepend(strip794);
    if(strip794.dataset.mounted803)return;
    strip794.dataset.mounted803='true';
    heading794.textContent='持武與徒手';
    heading794.style.cssText='grid-column:1/-1;font-size:13px;color:#a7e6d6;margin:0 0 2px';
    panel.addEventListener('click',event=>{
      const btn=event.target.closest('button[data-clip]');
      const row=combat794[btn?.dataset.clip];
      if(!row||strip794.style.display==='none'||btn.disabled)return;
      const key=row.baseClip||btn.dataset.clip;
      if(variant803(key)!==btn.dataset.clip){
        event.stopImmediatePropagation();
        action794.value=key;
        action794.onchange();
      }
    },true);
    const tidy=()=>{
      for(const box of panel.querySelectorAll('details')){
        const h=box.querySelector('summary');
        if(!h?.textContent.startsWith('其他動作')&&!box.classList.contains('weaponRange'))continue;
        const other=h.textContent.startsWith('其他動作');
        const all=[...box.querySelectorAll('button[data-clip]')];
        if(!all.length)continue;
        for(const button of all){
          const r=combat794[button.dataset.clip];
          button.hidden=!!r&&(other||!!r.baseClip);
        }
        const shown=all.filter(b=>!b.hidden);
        box.hidden=!shown.length;
        const title=h.textContent.split(' · ')[0];
        h.textContent=title+' · '+shown.filter(b=>!b.disabled).length+'/'+shown.length;
      }
    };
    tidy();
    const observer=new MutationObserver(tidy);
    for(const items of panel.querySelectorAll('[id^="clipGroup39-"]'))observer.observe(items,{childList:true});
  }

"""


def fix():
    assert REV == 803 and STAGE.name == "motion803"
    with socket.socket() as s:
        assert s.connect_ex(("127.0.0.1", PORT)) != 0
    pins = read(META)
    m.room.verify(STAGE, False, pins, URL, ENTRY)
    backup = OUT / "folded-picker"
    backup.mkdir(exist_ok=False)
    dst = STAGE / "studio.js"
    js = dst.read_text("utf8")
    js = once(
        js,
        "queueMicrotask(()=>($('roomPanel0')||$('motions').parentElement).prepend(strip794));",
        "queueMicrotask(attach803);",
    )
    js = once(
        js,
        "function update794(v){",
        PANEL + "function update794(v){ if(!strip794.dataset.mounted803)attach803();",
    )
    for f in [dst, META, OUT / "verified.json", OUT / "switch.json"]:
        if f.exists():
            shutil.copyfile(f, backup / f.name)
            assert m.digest(backup / f.name) == m.digest(f)
    dst.write_bytes(js.encode("utf8"))
    pins["inputs"]["studio.js"] = m.digest(dst)
    write(META, pins)
    m.room.verify(STAGE, False, pins, URL, ENTRY)
    print("803 panel", pins["inputs"]["studio.js"])


if __name__ == "__main__":
    fix()
