"""Capture every prior impacted pose without altering the live material."""
from challenge182 import capture,names
from cloth183 import room
import json


def contacts(folder=room):
    rows=json.loads((room/'challenge/result.json').read_text())
    select={c['name']:[i for i,r in enumerate(c['rows']) if any(r['hits'])] for c in rows}
    assert sum(map(len,select.values()))==12
    capture(select,folder,'contactShots')


if __name__=='__main__':contacts()
