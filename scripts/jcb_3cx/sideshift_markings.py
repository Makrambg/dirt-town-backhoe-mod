"""Low-profile vinyl markings on the flat sides of the rear arm."""
from build_loader_graphics import BAKED, add

# Outlines in a 10 by 10 lettering grid, with holes filled in panel black.
C = ((10,7),(7,7),(7,7.7),(3,7.7),(3,2.3),(7,2.3),(7,3),(10,3),
     (10,1.5),(8.5,0),(1.5,0),(0,1.5),(0,8.5),(1.5,10),(8.5,10),(10,8.5))
LETTERS = {
    'J': ((0,4),(3,4),(3,2.4),(6.7,2.4),(6.7,10),(10,10),(10,1.6),
          (8.4,0),(1.6,0),(0,1.6)),
    'C': C,
    'B': ((0,0),(0,10),(8.4,10),(10,8.5),(10,6),(8.9,5),(10,4),
          (10,1.5),(8.4,0)),
    '3': ((0,0),(0,2.3),(7,2.3),(7,3.9),(2,3.9),(2,6.1),(7,6.1),
          (7,7.7),(0,7.7),(0,10),(8.4,10),(10,8.5),(10,6),(8.9,5),
          (10,4),(10,1.5),(8.4,0)),
    'X': ((0,0),(3.3,5),(0,10),(3.5,10),(5,7.3),(6.5,10),(10,10),
          (6.7,5),(10,0),(6.5,0),(5,2.7),(3.5,0)),
}
BLACK = (21,23,24,255)
WHITE = (247,246,236,255)


def add_sideshift_markings(parts):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon

    by_name = {part.name: part for part in parts}
    for name, cy, cz, width, height, surface, slope, label in (
        ('backhoe_boom', 1.36, -.146, .76, .163, .104, -.13, 'JCB'),
        ('backhoe_stick', -.51, -.276, .46, .119, .121, .25, '3CX'),
    ):
        part = by_name[name]
        for side in (-1, 1):
            def decal(points, lift, color):
                # The outward face reads left to right on both boom panels.
                polygon = [Vector((u,v,0)) for u,v in points]
                for tri in tessellate_polygon([polygon]):
                    a,b,c = (polygon[i] for i in tri)
                    if (b-a).cross(c-a).z < 0:
                        b,c = c,b
                    coords = [add(part.origin, (side*(surface+lift), cy+side*u, cz+slope*side*u+v))
                              for u,v,_ in (a,b,c)]
                    part.triangle(BAKED, coords, color)

            w,h = width/2,height/2
            decal(((-w,-h),(w,-h),(w,h),(-w,h)),0,BLACK)
            for i,letter in enumerate(label):
                def glyph(points, lift, color):
                    decal([(((i-1)*11.3+x-5)*width/36,(y-5)*height/13.6)
                           for x,y in points],lift,color)
                glyph(LETTERS[letter],.001,WHITE)
                if letter == 'B':
                    for v in (2.1,6.1):
                        glyph(((3,v),(7,v),(7,v+1.8),(3,v+1.8)),.002,BLACK)
