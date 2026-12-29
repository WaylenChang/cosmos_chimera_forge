"""Distribute the uniform yarn tension reaction between the two fabric edges."""
from free246 import room,trial,change


def material(code,share):
    return change(code,'m===0?i/56:Math.sin(m*Math.PI*i/56)',f'm===0?i/56-{share}:Math.sin(m*Math.PI*i/56)')


if __name__=='__main__':
    code=(room/'studio.js').read_text(encoding='utf8')
    for share in [.5,.8]:
        trial(material(code,share),'share249_'+str(round(share*100)))
