from array import array
from math import floor
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

from inspect_glb import load_asset


class Image:
    def __init__(self, path):
        img = bpy.data.images.load(str(path), check_existing=False)
        self.width,self.height=img.size
        self.pixels=array('f',[0])*(self.width*self.height*4)
        img.pixels.foreach_get(self.pixels)
        bpy.data.images.remove(img)

    def sample(self,u,v):
        # glTF texture coordinates run down from the top of the image.
        x,y=(u%1)*self.width-.5, ((-v)%1)*self.height-.5
        ix,iy=floor(x),floor(y)
        dx,dy=x-ix,y-iy
        offsets=[((iy+j)%self.height*self.width+(ix+i)%self.width)*4 for j in (0,1) for i in (0,1)]
        weights=((1-dx)*(1-dy),dx*(1-dy),(1-dx)*dy,dx*dy)
        return tuple(sum(self.pixels[o+c]*w for o,w in zip(offsets,weights)) for c in range(4))


def source_images(path):
    doc,raw=load_asset(path)
    images=[]
    with TemporaryDirectory() as temp:
        for i in (0,4):
            image=doc['images'][i]
            view=doc['bufferViews'][image['bufferView']]
            offset=view.get('byteOffset',0)
            file=Path(temp)/f'texture-{i}.png'
            file.write_bytes(raw[offset:offset+view['byteLength']])
            images.append(Image(file))
    return images
