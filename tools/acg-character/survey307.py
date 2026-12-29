"""Use the same mounted multi-layer measurements as the 294 control."""
from cloth307 import room
import survey294
player='d7eb19226743d6aedd7cd3dedab61248e016c7ccd9555d54720b959f22f80e25'


def inputs():
    return survey294.inputs(room,player)


def verify(stage=False):
    survey294.verify(stage,room,player,19107)


if __name__=='__main__':verify(True)
