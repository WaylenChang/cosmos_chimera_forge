"""Attach a Windows observer to one identified Astra 25 playback. Never launch or stop Node."""
import argparse
import ctypes
import html
import json
import os
import subprocess
import sys
import time
import traceback
from ctypes import wintypes as wt
from pathlib import Path

from check_astra25 import ROLES, audit, require, sha


def publish(path, text):
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf8")
    for attempt in range(7):
        try:
            tmp.replace(path)
            return
        except PermissionError:
            if attempt == 6:
                raise
            time.sleep(0.1 * 2**attempt)


def status(d, state):
    counts = []
    for role in ROLES:
        file = d / (role + "-show.jsonl")
        counts.append(len(file.read_bytes().splitlines()) if file.exists() else 0)
    return (f'<meta charset=utf-8><meta http-equiv=refresh content=15>'
            f'<style>body{{font:18px system-ui;margin:5%;background:#102232;color:white}}a{{color:aquamarine}}</style>'
            f'<h2>Astra 25 · {html.escape(state)} · {sum(counts)}/948</h2>'
            f'<progress max=948 value={sum(counts)}></progress><p>{time.ctime()}</p>'
            f'<p>Roen / Yeh / Amemori · {counts}</p>'
            '<a href="fit.html">Fitting</a> · <a href="contact.csv">Contact</a> · '
            '<a href="recovery.log">Observer log</a> · <a href="play.log">Original log</a>'
            '<p>Original status writer failed. Playback and visual approval are separate.</p>')


def open_node(pid, expected_start):
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.restype = wt.HANDLE
    kernel.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    handle = kernel.OpenProcess(0x100000 | 0x1000, False, pid)
    require(handle, "Playback process unavailable")
    # Query after pinning the process object, so PID reuse cannot change the wait target.
    query = (f'Get-CimInstance Win32_Process -Filter "ProcessId={pid}" | '
             'Select-Object Name,CommandLine,@{n="Started";e={$_.CreationDate.ToString("s")}} | ConvertTo-Json')
    proc = json.loads(subprocess.check_output(["powershell.exe", "-NoProfile", "-Command", query],
                                               creationflags=subprocess.CREATE_NO_WINDOW))
    require(proc["Name"] == "node.exe" and proc["Started"] == expected_start and
            proc["CommandLine"].split() == ["node", "review25/verify.cjs", "show", *ROLES],
            "Wrong process or creation time")
    return kernel, wt.HANDLE(handle)


def observe(work, pid, started):
    d = work / "review25"
    kernel, handle = open_node(pid, started)
    try:
        print(time.ctime(), "Attached", pid, started, flush=True)
        while True:
            try:
                publish(d / "status.html", status(d, "Observing original playback"))
            except OSError as exc:
                print(time.ctime(), "Status unavailable", repr(exc), flush=True)
                ctypes.windll.user32.MessageBeep(0x30)
            result = kernel.WaitForSingleObject(handle, 10000)
            if result == 0:
                break
            require(result == 258, "Process wait failed")
            require(time.time() - (d / "play.log").stat().st_mtime < 420, "Playback stalled")
        code = wt.DWORD()
        require(kernel.GetExitCodeProcess(handle, ctypes.byref(code)) and code.value == 0,
                f"Node exit {code.value}")
    finally:
        kernel.CloseHandle(handle)
    require(audit(work, receipts_only=True), "Incomplete receipts")
    record = dict(pid=pid, started=started, failure=sha(d / "failure.txt"),
                  shows=[sha(d / (r + "-show.jsonl")) for r in ROLES])
    publish(d / "recovery.json", json.dumps(record, indent=2))
    publish(d / "status.html", status(d, "Playback completed after monitor recovery"))
    print(time.ctime(), "Validated complete receipts", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("pid", type=int)
    parser.add_argument("started", help="Local creation time YYYY-MM-DDTHH:MM:SS")
    parser.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    work = args.workspace.resolve(strict=True)
    d = work / "review25"
    if args.child:
        observe(work, args.pid, args.started)
        return
    require((d / "failure.txt").exists() and not (d / "recovery.json").exists(), "No pending recovery")
    kernel, handle = open_node(args.pid, args.started)
    kernel.CloseHandle(handle)
    with (d / "recovery.log").open("xb", buffering=0) as log:
        try:
            child = subprocess.Popen([sys.executable, "-B", "-u", __file__, *sys.argv[1:], "--child"],
                                     stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
            log.write(f"Watchdog {os.getpid()} observer {child.pid}\n".encode())
            require(child.wait() == 0, "Observer stopped. See recovery.log")
        except BaseException:
            log.write(traceback.format_exc().encode())
            try:
                publish(d / "status.html", status(d, "STOPPED · check recovery.log"))
            finally:
                ctypes.windll.user32.MessageBoxW(None, str(d / "recovery.log"), "Astra 25 observer stopped", 0x10010)
            raise


if __name__ == "__main__":
    main()
