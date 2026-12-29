import json, struct
import numpy as np

from stage_strap76 import rain
def load(r):
    b=(rain/(r+'.glb')).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:20+n])
    def fetch(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
        return np.frombuffer(b,dtype='<f4',offset=28+n+v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*3).reshape(-1,3)*1000
    return {o['name']:fetch(j['meshes'][o['mesh']]['primitives'][0]['attributes']['POSITION']) for o in j['nodes'] if 'mesh' in o}

def check_returns():
    meshes = load("amemori_sumiha")
    coat = meshes["Kosode"].astype(float)
    for name, column, rows in [("Lapel", 0, 26), ("Lapel.001", 6, 22)]:
        edge = meshes[name][287:].reshape(41, 7, 3)[:rows+1, column].astype(float)
        indices = []
        for point in edge:
            distances = np.linalg.norm(coat-point, axis=1)
            distances[indices] = np.inf
            indices.append(int(np.argmin(distances)))
        anchor = coat[indices]
        span = np.linalg.norm(anchor-edge, axis=1)
        cross = np.cross(np.diff(edge,axis=0), (anchor-edge)[:-1])
        other = np.cross(np.diff(anchor,axis=0), (anchor-edge)[1:])
        area = np.linalg.norm(np.vstack([cross,other]),axis=1)/2
        if not (area.min()>0 and span.max()<=25):
            raise ValueError(name)
        print(name, len(edge), "stations, original underside-to-jacket range (mm)",
              span.min().round(2),span.max().round(2),"minimum return triangle (mm^2)",area.min().round(2),
              "opposing adjacent normals",np.count_nonzero((cross*other).sum(1)<=0))

if __name__=="__main__":
    check_returns()
