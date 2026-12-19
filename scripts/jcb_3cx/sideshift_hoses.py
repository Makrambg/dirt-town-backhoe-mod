"""Static, part-local hydraulic dress-up for the side-shift rear arm."""

from math import cos, sin, tau

from build_loader_graphics import BAKED, add, cross, scale, sub, unit
from sideshift_geometry import REAR_OFFSET

RUBBER = (29, 32, 31, 255)
SADDLE = (57, 59, 54, 255)
FERRULE = (122, 128, 124, 255)
LATERAL = (1, 0, 0)
SIDES = 10
STEPS = 6

# GLB rest-pose coordinates (lateral, up, forward), in metres. The runs
# terminate on their own member rather than bridging an articulated joint.
BOOM = (
    (-.145, .98, -2.265), (-.145, 1.22, -2.203),
    (-.145, 1.50, -2.080), (-.145, 1.76, -2.055),
    (-.139, 2.12, -2.199), (-.130, 2.39, -2.343),
    (-.130, 2.59, -2.455), (-.130, 2.69, -2.493),
)
DIPPER = (
    (-.153, 2.51, -2.900), (-.153, 2.87, -2.820),
    (-.153, 3.19, -2.780), (-.144, 3.37, -2.750),
    (-.144, 3.452, -2.700), (-.144, 3.445, -2.599),
    (-.153, 3.38, -2.537), (-.153, 3.23, -2.475),
    (-.153, 3.03, -2.520),
)


def curve(points):
    """Sample a Catmull–Rom spline through the authored hose stations."""
    for i, (b, c) in enumerate(zip(points, points[1:])):
        a, d = points[max(0, i - 1)], points[min(len(points) - 1, i + 2)]
        for j in range(STEPS):
            t = j / STEPS
            yield tuple(.5 * (2*q + t*((r-p) + t*((2*p-5*q+4*r-s) +
                         t*(3*q-3*r+s-p)))) for p, q, r, s in zip(a, b, c, d))
    yield points[-1]


def add_bundle(part, route, clips):
    stations = tuple(curve(tuple(add(p, REAR_OFFSET) for p in route)))
    frames = []
    for i, p in enumerate(stations):
        tangent = unit(sub(stations[min(i + 1, len(stations) - 1)], stations[max(0, i - 1)]))
        across = unit(cross(tangent, LATERAL))
        normal = cross(across, tangent)
        frames.append((p, normal, across, tangent))

    for offset in (-.011, .011):
        centers = [add(p, scale(v, offset)) for p, _, v, _ in frames]
        rings = []
        for center, (_, u, v, _) in zip(centers, frames):
            radial = tuple(add(scale(u, cos(tau*k/SIDES)), scale(v, sin(tau*k/SIDES)))
                           for k in range(SIDES))
            rings.append(tuple((add(center, scale(n, .009)), n) for n in radial))
        for ring, following in zip(rings, rings[1:]):
            for k in range(SIDES):
                j = (k + 1) % SIDES
                for tri in ((ring[k], ring[j], following[j]), (ring[k], following[j], following[k])):
                    points, normals = zip(*tri)
                    part.triangle(BAKED, points, RUBBER, normals)
        for center, (_, _, _, tangent), sign in ((centers[0], frames[0], 1),
                                                 (centers[-1], frames[-1], -1)):
            part.tube(add(center, scale(tangent, -.007*sign)),
                      add(center, scale(tangent, .021*sign)), .012, BAKED, FERRULE, sides=8)
            part.tube(center, add(center, (.053, 0, 0)), .009, BAKED, FERRULE, sides=8)

    # Saddles bridge the two hoses; the painted steel side face supports each.
    for index, depth in clips:
        center, u, v, tangent = frames[index * STEPS]
        part.box(add(center, scale(u, depth/2 - .012)),
                 (depth/2 + .003, .026, .016), BAKED, SADDLE, axes=(u, v, tangent))
        for end in (-.021, .021):
            pin = add(add(center, scale(v, end)), scale(u, -.014))
            part.tube(pin, add(pin, scale(u, -.004)), .004, BAKED, FERRULE, sides=6)


def add_sideshift_hoses(parts):
    """Add meshes only, after the rear-frame builder has applied its offset."""
    by_name = {part.name: part for part in parts}
    add_bundle(by_name["backhoe_boom"], BOOM, ((1, .036), (3, .056), (5, .043)))
    add_bundle(by_name["backhoe_stick"], DIPPER, ((1, .048), (3, .041), (7, .031)))
