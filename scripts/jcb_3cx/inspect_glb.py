import json
from collections import defaultdict
from pathlib import Path
import struct
import sys


def load_asset(path):
    file = path.read_bytes()
    magic, version, _ = struct.unpack_from('<4s2I', file)
    assert (magic, version) == (b'glTF', 2)
    length = struct.unpack_from('<I', file, 12)[0]
    data = json.loads(file[20:20+length])
    binary = memoryview(file)[28+length:]
    return data, binary


def accessor(document, binary, index):
    access = document['accessors'][index]
    view = document['bufferViews'][access['bufferView']]
    fmt = struct.Struct('<' + {'SCALAR':'','VEC2':'2','VEC3':'3'}[access['type']] +
                        {5123:'H',5125:'I',5126:'f'}[access['componentType']])
    offset = view.get('byteOffset', 0) + access.get('byteOffset', 0)
    stride = view.get('byteStride', fmt.size)
    return [fmt.unpack_from(binary, offset + i*stride) for i in range(access['count'])]


def connected(source):
    document, binary = load_asset(source)
    unique = {}
    positions, normals, uv, faces = [], [], [], []
    parents = []

    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for mesh in document['meshes']:
        for prim in mesh['primitives']:
            p, n, tex = [accessor(document, binary, prim['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')]
            indices = [i[0] for i in accessor(document, binary, prim['indices'])]
            start = len(positions)
            positions.extend(p)
            normals.extend(n)
            uv.extend(tex)
            welded = []
            for point in p:
                key = tuple(round(v,3) for v in point)
                if key not in unique:
                    unique[key] = len(parents)
                    parents.append(len(parents))
                welded.append(unique[key])
            for offset in range(0,len(indices),3):
                a,b,c = indices[offset:offset+3]
                ar,br,cr = [find(welded[i]) for i in (a,b,c)]
                parents[br] = ar
                parents[cr] = ar
                faces.append((start+a,start+b,start+c))
    components = defaultdict(list)
    for face in faces:
        first = positions[face[0]]
        key = tuple(round(v,3) for v in first)
        components[find(unique[key])].append(face)
    return positions,normals,uv,sorted(components.values(),key=len,reverse=True)


if __name__ == '__main__':
    points,_,_,components = connected(Path(sys.argv[1]))
    print(len(components),'components')
    for i,faces in enumerate(components):
        coords = list(zip(*(points[v] for v in {v for f in faces for v in f})))
        lo,hi = tuple(map(min,coords)),tuple(map(max,coords))
        center = [(x+y)/2 for x,y in zip(lo,hi)]
        def display(values): return ' '.join(f'{v:6.1f}' for v in values)
        print(f'{i:3} {len(faces):6} {display(lo)} | {display(hi)} | {display(center)}')
