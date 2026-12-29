"""Overlap chest fitting with skirt work using guarded static influence streams."""
import perf329
import perf358
import perf379
import perf380
import perf381
from perf329 import release

room=release.BASE/'perf385'
port=19195


def transform(source,binary):
    return perf381.add_streams(perf358.add_chest(perf380.transform(source,binary,room)))


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf379.compile_cloth(room))
