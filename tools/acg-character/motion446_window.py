"""Use a separate window in the already-running headless room browser for cloth startup."""

from measure328 import run
from motion429_rig import require


def in_window(code):
    marker = "params:{url:'about:blank',background:true}"
    require(code.count(marker) == 1, "review tab creation hook")
    return code.replace(
        marker, "params:{url:'about:blank',newWindow:true,background:true}"
    )


def session(candidate, parity, folder, strip, edit):
    def change(code, old, dirname):
        return in_window(edit(code, old, dirname))

    return run(candidate, parity, folder, strip, change)
