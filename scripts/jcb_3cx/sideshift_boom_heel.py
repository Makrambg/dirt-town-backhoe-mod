"""Reshape the side-shift boom heel without moving either hydraulic or hinge pins."""

from math import sqrt

from rig_geometry import PIVOTS

SOURCE_BOOM_SHELL = 37
HEEL_BLEND_END = .98
_, PIN_Y, PIN_Z = PIVOTS["backhoe_boom"]


def smoothstep(t):
    t = max(0., min(1., t))
    return t * t * (3 - 2 * t)


def heel_point(point):
    x, y, z = point
    taper = 1 - smoothstep((y - .710) / (HEEL_BLEND_END - .710))
    rise = y - PIN_Y
    # Round the lower rear corner about the pin, then gradually deepen the
    # section up the heel. Do not move the forward web or the source pin.
    radius = .084
    if rise < 0:
        rear_depth = sqrt(radius**2 - min(-rise, .078)**2)
    else:
        rear_depth = radius + .46 * rise
    rear_excess = max(0., PIN_Z - rear_depth - z)
    return x, y, z + .56 * taper * rear_excess


def reshape_heel(point, normal):
    """Transform the original smooth normals with the local deformation."""
    result = heel_point(point)
    z = result[2]
    if point[1] >= HEEL_BLEND_END:
        return result, normal
    h = .00001
    px, py, pz = point
    dy = (heel_point((px, py + h, pz))[2] - z) / h
    dz = (heel_point((px, py, pz + h))[2] - z) / h
    # The deformation only changes depth; leave the clevis width intact.
    nx, ny, nz = normal
    nz /= dz
    ny -= nz * dy
    return result, (nx, ny, nz)


def add_boom_ram_saddle(post):
    """Replace the square support behind the boom lift-ram pin."""
    from build_loader_graphics import PAINT
    from rig_geometry import BOOM_BASE

    # Counterclockwise in the x-axis end plane (u = -z, v = y).
    # All four sections fit within the envelope of the former block.
    outline = (
        (-.112, -.045), (-.089, -.059), (-.042, -.067),
        (-.016, -.057), (.006, -.046), (.021, -.026),
        (.024, 0), (.021, .025), (.006, .045), (-.017, .059),
        (-.043, .067), (-.089, .059), (-.112, .045),
    )
    x, y, z = BOOM_BASE
    rings = [
        [(x + dx, y + v * scale, z - u * scale) for u, v in outline]
        for dx, scale in ((-.070, .82), (-.052, 1.), (.052, 1.), (.070, .82))
    ]
    for start, end in zip(rings, rings[1:]):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            post.quad(PAINT, (start[i], start[j], end[j], end[i]))
    for i in range(1, len(outline) - 1):
        post.triangle(PAINT, (rings[0][0], rings[0][i + 1], rings[0][i]))
        post.triangle(PAINT, (rings[-1][0], rings[-1][i], rings[-1][i + 1]))
