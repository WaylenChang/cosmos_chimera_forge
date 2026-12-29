"""Test a rotation-invariant angular hinge on both faces of the original sleeve cut."""
from hold218 import trial,room,digest
from pathlib import Path


def material(code):
    start=code.index(' const delta152=new V();')
    end=code.index(' // Solve each continuous strip',start)
    return code[:start]+Path(__file__).with_name('hinge220.js').read_text()+code[end:]


if __name__=='__main__':
    if digest(room/'studio.js')!='d4810ea1bb3c97b6c2c3b541daf4251457a3ad1c6828d08a0093e86bad4c54a0':
        raise ValueError('Player drift')
    trial(material,room/'probe220',19020)
