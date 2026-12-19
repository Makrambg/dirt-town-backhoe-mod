"""Reprofile the side-shift kingpost's original paired casting cheeks."""

from math import sqrt

from build_loader_graphics import BAKED, add, cross, scale, sub

SOURCE_KINGPOST_CASTING = 91
# Heights and material removed from the aft edge, in original GLB metres.
# Leave the lower hinge and swing-ram seats full, relieve the two bays above
# them, and roll the crown back in above the upper swing bearing.
SECTION_RELIEF = (
    (.680, 0.), (.704, .008), (.738, .036), (.779, .074),
    (.815, .077), (.851, .065), (.886, .058), (.917, .063),
    (.951, .083), (.994, .102), (1.029, .104), (1.064, .084),
    (1.100, .046), (1.134, .022), (1.153, .020), (1.165, .023), (1.198, .042),
    (1.233, .070), (1.269, .100), (1.292, .119),
)
FRONT_WEB = -2.084
DEPTH = .1764
CROWN_START = 1.153
SECTION_PLANES = tuple((1, height) for height, _ in SECTION_RELIEF) + ((2, FRONT_WEB),)


def relief(height):
    for (low, near), (high, far) in zip(SECTION_RELIEF, SECTION_RELIEF[1:]):
        if low <= height <= high:
            return near + (far - near) * (height - low) / (high - low)
    return 0. if height < SECTION_RELIEF[0][0] else SECTION_RELIEF[-1][1]


def cast_point(point):
    x, y, z = point
    engaged = max(0., min(1., (FRONT_WEB - z) / DEPTH))
    # Cut the outsides a little more than the inside so the outer edges
    # roll in toward the pin seats rather than ending on a sharp flange.
    outer = max(0., min(1., (abs(x) - .0623) / .0092))
    # The upper crown slopes inward instead of sticking up as a square tab.
    rounded_top = y - max(0., y - CROWN_START) * (.28 + .15 * engaged)
    return x, rounded_top, z + relief(y) * engaged * (1. + .11 * outer)


def blend(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def clip(poly, axis, plane, positive):
    """Clip a polygon while carrying its source normals and vertex colour."""
    result = []
    for a, b in zip(poly, (*poly[1:], poly[0])):
        da, db = a[axis] - plane, b[axis] - plane
        if (da if positive else -da) >= 0:
            result.append(a)
        if da * db < 0:
            edge = list(blend(a, b, da / (da - db)))
            edge[axis] = plane
            result.append(tuple(edge))
    return result


def deform(vertex):
    point, normal, rgb = vertex[:3], vertex[3:6], vertex[6:]
    if normal == (0., 0., 0.):
        normal = (0., 1., 0.)
    h = .00001
    axes = ((h, 0., 0.), (0., h, 0.), (0., 0., h))
    jx, jy, jz = (scale(sub(cast_point(add(point, d)), cast_point(sub(point, d))), .5 / h)
                  for d in axes)
    # The cofactor matrix transforms surface normals under the small loft.
    nx, ny, nz = normal
    n = add(add(scale(cross(jy, jz), nx), scale(cross(jz, jx), ny)), scale(cross(jx, jy), nz))
    length = sqrt(sum(v*v for v in n))
    return (*cast_point(point), *scale(n, 1 / length), *(round(v) for v in rgb), 255)


def add_cast_face(part, triangle):
    # Split long triangles at the loft stations and at the unchanged front
    # web. Both neighbouring source triangles use the same section planes.
    polys = [triangle]
    for axis, plane in SECTION_PLANES:
        split = []
        for poly in polys:
            if min(v[axis] for v in poly) < plane < max(v[axis] for v in poly):
                split.extend(clip(poly, axis, plane, keep) for keep in (False, True))
            else:
                split.append(poly)
        polys = split
    output = part.faces[BAKED]
    for poly in polys:
        verts = [deform(v) for v in poly]
        for j in range(1, len(verts) - 1):
            face = (verts[0], verts[j], verts[j + 1])
            xyz = [v[:3] for v in face]
            area = cross(sub(xyz[1], xyz[0]), sub(xyz[2], xyz[0]))
            if sum(v*v for v in area) > 1e-17:
                output.append(tuple((*sub(v[:3], part.origin), *v[3:]) for v in face))
