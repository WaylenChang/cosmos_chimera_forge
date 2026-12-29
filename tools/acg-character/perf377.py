"""Use the verified current product path with parallel panel recovery."""
import perf329
import perf370
import perf372
import perf374
import perf375
from perf329 import release,here

room=release.BASE/'perf377'
port=19187


def transform(source,binary,room=room):
    return perf375.add_products(perf374.transform(source,binary,room))


if __name__=='__main__':
    perf329.build(room,port,transform,lambda:perf370.compile_cloth(room,perf372.panel))
