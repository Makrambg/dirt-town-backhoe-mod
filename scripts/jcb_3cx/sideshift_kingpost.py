"""Open, 3DX-inspired rear mount around the unchanged 3CX pin centres."""

from math import cos, sin, tau

from build_loader_graphics import BAKED, DARK, PAINT, STEEL, add, cross, scale, sub, unit
from rig_geometry import BOOM_BASE, PIVOTS
from sideshift_hoses import curve

SOURCE_KINGPOST_CASTING = 91
LOCK_RED = (169, 36, 31, 255)
HOSE = (26, 28, 29, 255)


def bevel(part, outline, ring_at, stations, material=PAINT, color=(255, 255, 255, 255)):
    """Bevel a convex casting outline between four parallel sections."""
    u0, v0 = (sum(col) / len(outline) for col in zip(*outline))
    area = sum(u*y - x*v for (u, v), (x, y) in zip(outline, (*outline[1:], outline[0])))
    if area < 0:
        outline = outline[::-1]
    rings = [[ring_at(depth, u0 + (u - u0)*size, v0 + (v - v0)*size)
              for u, v in outline] for depth, size in stations]
    for near, far in zip(rings, rings[1:]):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            part.quad(material, (near[i], near[j], far[j], far[i]), color)
    for i in range(1, len(outline) - 1):
        part.triangle(material, (rings[0][0], rings[0][i + 1], rings[0][i]), color)
        part.triangle(material, (rings[-1][0], rings[-1][i], rings[-1][i + 1]), color)


def side_plate(part, left, right, outline, material=PAINT, color=(255, 255, 255, 255)):
    """Side outline is in (rearward distance, height)."""
    edge = min(.008, (right-left)/4)
    bevel(part, outline, lambda x, u, y: (x, y, -u),
          ((left, .92), (left+edge, 1.), (right-edge, 1.), (right, .92)), material, color)


def deck(part, height, thickness, outline):
    """Horizontal plate with an eased cast rim; outline is in (x, -z)."""
    y = height-thickness/2
    bevel(part, outline, lambda h, x, u: (x, h, -u),
          ((y, .94), (y+.009, 1.), (y+thickness-.009, 1.), (y+thickness, .94)))


def add_post(post):
    """Rotating side cheeks, seated bearing bosses, and the lift-ram pin cap."""
    # The cheeks taper from the boom hinge into the upper bearing rather than
    # continuing up into a tall rectangular crown. The lift eye remains open.
    for left, right in ((-.086, -.062), (.062, .086)):
        side_plate(post, left, right,
                   ((2.117, .647), (2.158, .652), (2.195, .642), (2.269, .604),
                    (2.308, .570), (2.321, .543), (2.307, .513),
                    (2.276, .492), (2.213, .484), (2.115, .490),
                    (2.060, .505), (2.043, .525), (2.055, .581), (2.095, .630)))
        side_plate(post, left, right,
                   ((2.024, .550), (2.086, .556), (2.148, .683), (2.157, .858),
                    (2.144, .932), (2.097, .996), (2.043, 1.024), (2.005, .982)))
        side_plate(post, left, right,
                   ((1.978, 1.008), (2.003, .981), (2.125, .957), (2.123, 1.019),
                    (2.075, 1.053), (2.026, 1.061), (1.987, 1.046)))
    # Short rounded webs connect the cheeks to the existing vertical kingpin.
    for y, radius in ((.585, .074), (1.022, .074)):
        post.tube((0, y-.020, -1.998), (0, y+.020, -1.998), radius, PAINT, sides=24)
        post.tube((0, y-.023, -1.998), (0, y-.020, -1.998), radius*.88, DARK, sides=24)
    _, y, z = BOOM_BASE
    post.tube((-.097, y, z), (.097, y, z), .034, STEEL, sides=24)
    for side in (-1, 1):
        # The small dark plug is nearly flush within the painted pin boss.
        post.tube((side*.083, y, z), (side*.100, y, z), .054, PAINT, sides=24)
        post.tube((side*.100, y, z), (side*.102, y, z), .036, DARK, sides=24)
        post.tube((side*.102, y, z), (side*.105, y, z), .013, STEEL, sides=8)


def routed_hose(part, route, radius):
    """One continuous tube, fixed to the carriage on both sides of the bay."""
    points = tuple(curve(route))
    rings = []
    for i, p in enumerate(points):
        tangent = unit(sub(points[min(i+1, len(points)-1)], points[max(i-1, 0)]))
        u = unit(cross((0, 1, 0), tangent))
        v = cross(tangent, u)
        ns = [add(scale(u, cos(tau*j/10)), scale(v, sin(tau*j/10))) for j in range(10)]
        rings.append([(add(p, scale(n, radius)), n) for n in ns])
    for a, b in zip(rings, rings[1:]):
        for i in range(10):
            j = (i+1) % 10
            for tri in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                ps, ns = zip(*tri)
                part.triangle(BAKED, ps, HOSE, ns)
    for end, neighbor in ((points[0], points[1]), (points[-1], points[-2])):
        inward = unit(sub(neighbor, end))
        part.tube(add(end, scale(inward, -.010)), add(end, scale(inward, .014)),
                  radius*1.27, STEEL, sides=8)


def add_carriage_casting(carriage):
    """Fixed casting with a recessed hose bay and open lower swing-ram bay."""
    # Called after REAR_OFFSET, in the same frame as the slide jaws.
    outline = ((-.249, 1.969), (.249, 1.969), (.253, 2.018), (.245, 2.072),
               (.224, 2.131), (.197, 2.175), (.132, 2.270),
               (.092, 2.371), (.067, 2.414), (.035, 2.429),
               (-.035, 2.429), (-.067, 2.414), (-.092, 2.371),
               (-.132, 2.270), (-.197, 2.175), (-.224, 2.131),
               (-.245, 2.072), (-.253, 2.018))
    deck(carriage, 1.089, .041, outline)
    deck(carriage, .466, .037, outline)
    deck(carriage, .737, .035,
         ((-.207, 1.975), (.207, 1.975), (.198, 2.076), (.134, 2.176),
          (.068, 2.220), (-.068, 2.220), (-.134, 2.176), (-.198, 2.076)))
    for sign in (-1, 1):
        left, right = sorted((sign*.209, sign*.245))
        # The spine stays toward the rails; the cylinder and hose openings
        # stay clear toward the boom. Short knees merge into both decks.
        side_plate(carriage, left, right,
                   ((1.975, .477), (2.040, .465), (2.067, .489), (2.069, .561),
                    (2.050, .592), (2.044, .661), (2.077, .722),
                    (2.079, 1.022), (2.104, 1.073), (2.093, 1.097),
                    (2.039, 1.104), (1.987, 1.090), (1.969, 1.045)))
        side_plate(carriage, left, right,
                   ((2.027, .720), (2.109, .724), (2.133, .744),
                    (2.102, .764), (2.034, .767)))
        # Retainers on the rail side are separate from the swing pivot.
        x = sign*.224
        carriage.tube((x, .783, -2.055), (x, .982, -2.055), .012, DARK)
        for y in (.785, .983):
            carriage.tube((x, y, -2.051), (x, y, -2.083), .018, STEEL, sides=8)
    for y, direction in ((1.109, 1), (.448, -1)):
        carriage.tube((0, y, -2.358), (0, y+direction*.013, -2.358), .058, PAINT, sides=24)
        carriage.tube((0, y+direction*.013, -2.358), (0, y+direction*.017, -2.358),
                      .040, DARK, sides=24)
    # Pairs of service loops are recessed behind the rotating post. Both ends
    # live on the fixed casting; nothing rigid crosses the moving seam.
    for level, y in enumerate((.786, .842, .903, .969)):
        for sign in (-1, 1):
            stagger = ((level + (sign > 0)) % 3 - 1)*.008
            route = tuple((sign*x, y+dy, z) for x, dy, z in
                          ((.207,.012,-2.080), (.169,.007,-2.099-stagger), (.109,0,-2.129),
                           (.069,-.009+stagger,-2.139), (.047,-.004,-2.125),
                           (.034,.017,-2.067)))
            routed_hose(carriage, route, .0095 + (level % 2)*.0015)
    # Red transport handle and its small pivot sit forward of the swing plane.
    carriage.tube((-.025, 1.104, -2.266), (-.025, 1.130, -2.266), .056, PAINT, sides=24)
    side_plate(carriage, -.047, -.013,
               ((2.241, 1.131), (2.250, 1.110), (2.277, 1.117), (2.303, 1.221),
                (2.292, 1.244), (2.267, 1.237)), BAKED, LOCK_RED)
    carriage.tube((-.063, 1.233, -2.285), (.003, 1.233, -2.285),
                  .014, BAKED, LOCK_RED)
    carriage.tube((-.052, 1.133, -2.261), (-.047, 1.133, -2.261), .013, STEEL)
