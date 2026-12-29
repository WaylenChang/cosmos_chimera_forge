"""Experiment with worker notification at submission in a separate 807B sibling."""

import os

os.environ["AMEMORI807_B"] = "1"
import subprocess
from motion807_stage import (
    STAGE as PREV,
    OUT as BASE,
    ENTRY,
    read,
    write,
    once,
    digest,
    m,
)

STAGE = PREV.with_name("motion807c")
PORT = 19622
URL = "http://127.0.0.1:19622"
OUT = BASE.with_name("room807c")


def early(code):
    # Arm the existing waiters as soon as the actor is submitted. Registering
    # only at RAF can miss an entire display interval when the GPU is busy.
    # Do not paint two completed poses between display opportunities.
    code = once(
        code,
        "  try{pump(now)}finally{scheduled799=false}",
        """  try{pump(now)}finally{scheduled799=false}
  if(changed&&pending799&&mail806.size&&Atomics.waitAsync)wait807(current);""",
    )
    begin = code.index("  if(changed&&pending799&&mail806.size&&Atomics.waitAsync){")
    end = code.index("  if(!delivered)paint806(v);", begin)
    code = (
        code[:begin]
        + """  if(changed&&pending799&&mail806.size&&Atomics.waitAsync&&wait807(v))return;
"""
        + code[end:]
    )
    code = once(
        code,
        " let waiting806=null,presentedBetween806=false;",
        """ let waiting806=null,presentedBetween806=false;
 function wait807(v){
  const task=pending799;
  if(waiting806===task)return true;
  const ready=ready806();
  if(!ready)return false;
  waiting806=task;
  ready.then(()=>{
   if(waiting806===task)waiting806=null;
   if(pending799!==task||v!==current||v!==views[0]||document.hidden||focus==='reference'||presentedBetween806)return;
   paint806(v);presentedBetween806=true;
  });
  return true;
 }""",
    )
    return code.replace("807B · 雨森 武器攻防", "807C · 雨森 武器攻防")


def stage():
    from motion807_stage import verify

    verify()
    assert not STAGE.exists()
    pins = read(PREV / "807.json")
    assert pins["inputs"]["studio.js"].startswith("924da69c")
    OUT.mkdir(exist_ok=True)
    STAGE.mkdir()
    for key, hashcode in (pins["inputs"] | pins["generated"]).items():
        src, dst = PREV / key, STAGE / key
        assert digest(src) == hashcode
        if key in ("studio.js", "verify.cjs"):
            body = src.read_text("utf8")
            if key == "studio.js":
                body = early(body)
            else:
                body = once(body, "127.0.0.1:19621", "127.0.0.1:19622")
            dst.write_bytes(body.encode())
            subprocess.run(["node", "--check", str(dst)], check=True)
            pins["inputs"][key] = digest(dst)
        else:
            dst.hardlink_to(src)
    for key in ("trial.json", "plan.json", "menu.json"):
        (OUT / key).write_bytes((BASE / key).read_bytes())
    write(STAGE / "807.json", pins)
    write(STAGE / "stage.json", {"port": PORT})
    m.room.verify(STAGE, False, pins, URL, ENTRY)
    print("807C", pins["inputs"]["studio.js"])


if __name__ == "__main__":
    stage()
