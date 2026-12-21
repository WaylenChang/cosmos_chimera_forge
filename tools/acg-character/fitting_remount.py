"""Add a real equipment remount to new 62/63 captures. Preserve archived scripts."""


def with_remount(script):
    for old, new in (
        ("'loaded','remount'", "'loaded','unloaded','remount'"),
        ("mode==='loaded'?style:'off'", "['loaded','remount'].includes(mode)?style:'off'"),
        ("    const start=tex.length;", """    const strap=role==='roen'?'Shoulder harness':'Shoulder strap';
    const straps=seen.filter(n=>n.split('.')[0]===strap);
    const loaded=mode==='loaded'||mode==='remount';
    if(straps.length!==(loaded?2:0))throw Error('Unexpected visible straps '+mode);
    const start=tex.length;"""),
    ):
        if script.count(old) != 1:
            raise ValueError(f"Unexpected capture template near {old}")
        script = script.replace(old, new)
    return script

