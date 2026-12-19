"""Editable geometry for the 3CX sideshift rear frame."""

from math import dist
import struct

REAR_OFFSET = (0, 0, -.36)
CARRIAGE_ORIGIN = (0, .80, -2.358)
TRAVEL = .55
RAIL_BOXES = (
    ((0, .70, -1.835), (1.035, .068, .075)),
    ((0, 1.08, -1.835), (1.035, .068, .075)),
)
CARRIAGE_BOX = ((0, .89, -1.976), (.275, .260, .065))
LEG_X = 1.015
LEG_Z = -1.825
LEG_ORIGIN_Y = 1.20
LEG_STROKE = .60
HOUSING_CENTER_Y = .82
HOUSING_HALF = (.10, .40, .10)
LEG_CENTER_Y = .70
LEG_HALF = (.065, .31, .065)
PAD_CENTER_Y = .36
PAD_HALF = (.145, .045, .12)

SHIFT_EYE = (-.99, .89, -1.875)
SHIFT_ROD_EYE = (.28, .89, -1.875)
SHIFT_LENGTH = .69
SLEEVE_LENGTH = .70

# Visual swing eyes in the original GLB frame, before REAR_OFFSET.
# Both cylinders fit between the source lower plate and the pipe shelf.
SIDESHIFT_SWING_LENGTH = .310
SIDESHIFT_SWING_RAMS = tuple(
    (f"swing_{side}", "body", "swing_post", (sign*.29, .624, -1.630),
     (sign*.116, .624, -2.052), SIDESHIFT_SWING_LENGTH, .047)
    for side, sign in (("l", 1), ("r", -1))
)


# Fixed kingpost parts from the center-mount GLB. The existing rotating post
# and its manifold are already exported separately by the shared component map.
CARRIAGE_COMPONENTS = frozenset({
    5, 17, 29, 30, 31, 32, 33, 34, 35, 36,  # Hose loops and hard lines.
    71, 73, 78, 108, 111, 235, 236, 311, 338, 339, 538, 542, 543, 560,
})
CARRIAGE_ADAPTER_START_Z = -1.70
CARRIAGE_ADAPTER_DEPTH_SCALE = .40
BACKHOE_HARD_LINES = frozenset(range(29, 37))

# The source bakes the angled leg beams (172/173) and their fittings into
# the chassis. Keep the fenders and chassis crossmembers.
REMOVED_COMPONENTS = frozenset({
    66, 67, 81, 87, 139, 145, 172, 173, 550, 561, 669, 670,
    # Upper pivot ears, caps, pads and fasteners around the angled beams.
    85, 89, 134, 146, 175, 178, 181, 182, 196, 197, 231, 232, 233, 234,
    326, 327, 335, 336, 353, 354, 367, 368, 376, 377, 383, 385, 395, 396, 403,
    412, 413, 415, 417, 424, 428, 436, 442, 446, 453, 459, 470, 479, 488,
    495, 496, 509, 518, 519, 526, 527, 577, 585, 588, 592, 593, 594, 595,
    607, 609, 613, 617, 625, 632, 643, 658, 659,
})

V30_PARTS = frozenset({
    "loader_arm", "bracket", "level_rocker", "level_link", "front_rocker",
    "front_link", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr",
})


def fit_kingpost_adapter(component, point, normal):
    """Fit the source base and pipes to the available depth on the slider."""
    x, y, z = point
    depth_scale = 1.0
    if z > CARRIAGE_ADAPTER_START_Z:
        depth_scale = CARRIAGE_ADAPTER_DEPTH_SCALE
        z = CARRIAGE_ADAPTER_START_Z + (z - CARRIAGE_ADAPTER_START_Z) * depth_scale

    # The source outlets cross the swing seam in the folded pose. Keep their
    # bends, but bring their fittings back to the fixed side of the seam.
    if component in BACKHOE_HARD_LINES or component == 17:
        pipe_scale = .56 if component == 17 else .62
        mounting_plane = -1.625
        z = mounting_plane + (z - mounting_plane) * pipe_scale
        depth_scale *= pipe_scale
    if component in (73, 311):
        z += .044  # Clearance between the boom lock and kingpost at full swing.

    nx, ny, nz = normal
    return (x, y, z), (nx, ny, nz / depth_scale)


def reuse_v30_parts(vehicle, path):
    """Keep installed v30 front loader and wheel triangles in their original frames."""
    data = path.read_bytes()
    magic, version, nodes, primitives, vertices, indices = struct.unpack_from("<4s5I", data)
    if (magic, version) != (b"DIGM", 4):
        raise ValueError(f"{path} is not a DIGM v4 mesh")
    target = {part.name: part for part in vehicle if part.name in V30_PARTS}
    names = []
    positions = []
    for i in range(nodes):
        raw, parent, x, y, z, *_ = struct.unpack_from("<32si7f", data, 24 + 64 * i)
        name = raw.partition(b"\0")[0].decode()
        names.append(name)
        base = positions[parent] if parent >= 0 else (0, 0, 0)
        positions.append(tuple(a + b for a, b in zip(base, (x, y, z))))
        if name in target:
            part = target[name]
            old_parent = names[parent] if parent >= 0 else None
            if old_parent != part.parent or dist(positions[i], part.origin) > 1e-6:
                raise ValueError(f"V30 mesh frame differs for {name}")
            part.faces.clear()

    primitive_start = 24 + 64 * nodes
    vertex_start = primitive_start + 20 * primitives
    index_start = vertex_start + 28 * vertices
    for i in range(primitives):
        node, material, first, count, base = struct.unpack_from("<5I", data, primitive_start + 20 * i)
        part = target.get(names[node])
        if part is None:
            continue
        if count % 3 or first + count > indices:
            raise ValueError(f"Invalid v30 triangle indices for {part.name}")
        local_indices = struct.unpack_from(f"<{count}I", data, index_start + 4 * first)
        cached = {
            index: struct.unpack_from("<6f4B", data, vertex_start + 28 * (base + index))
            for index in set(local_indices)
        }
        part.faces[material].extend(
            tuple(cached[index] for index in local_indices[start:start + 3])
            for start in range(0, count, 3)
        )
    if target.keys() != V30_PARTS or any(not part.faces for part in target.values()):
        raise ValueError("Missing v30 front linkage or wheel geometry")


def chamfered_outline(half_width, half_height, corner):
    """Eight-point outline for slabs and telescoping box sections."""
    w, h, c = half_width, half_height, corner
    return ((-w+c, -h), (w-c, -h), (w, -h+c), (w, h-c),
            (w-c, h), (-w+c, h), (-w, h-c), (-w, -h+c))


def plate(part, center, half, corner, material):
    x, y, z = center
    w, h, d = half
    part.profile((x, y, z-d), (x, y, z+d), chamfered_outline(w, h, corner), material)


def tower_lamp(chassis, x):
    """Fit the road lamp low in the outboard tower face, separate from the work lights."""
    from build_loader_graphics import BAKED, DARK, PAINT

    outward = 1 if x > 0 else -1
    x += .019 * outward
    plate(chassis, (x, .590, LEG_Z-.097), (.054, .081, .016), .013, PAINT)
    plate(chassis, (x, .590, LEG_Z-.114), (.044, .066, .009), .010, DARK)
    for y, h, color in ((.607, .027, (202, 34, 24, 255)),
                        (.564, .014, (235, 138, 30, 255))):
        chassis.box((x, y, LEG_Z-.124), (.031, h, .004), BAKED, color)
    # A shallow open cage stands clear of both lens faces.
    for dx in (-.039, .039):
        chassis.box((x+dx, .590, LEG_Z-.130), (.006, .056, .010), DARK)
    for y in (.539, .583, .641):
        chassis.box((x, y, LEG_Z-.130), (.041, .005, .010), DARK)


def cast_pivot_web(carriage):
    """Round the cast transition from the wide clamp jaws to the pivot mount."""
    from build_loader_graphics import PAINT

    rings = []
    for z, w, h, corner in ((-1.929, .236, .168, .053),
                             (-1.995, .228, .169, .060),
                             (-2.050, .189, .158, .058),
                             (-2.097, .150, .132, .051)):
        rings.append([(x, .89+y, z) for x, y in chamfered_outline(w, h, corner)])
    for front, rear in zip(rings, rings[1:]):
        for i in range(len(front)):
            j = (i+1) % len(front)
            carriage.quad(PAINT, (front[i], rear[i], rear[j], front[j]))
    for i in range(1, len(rings[0])-1):
        carriage.triangle(PAINT, (rings[0][0], rings[0][i], rings[0][i+1]))
        carriage.triangle(PAINT, (rings[-1][0], rings[-1][i+1], rings[-1][i]))


def rear_rail_frame(chassis):
    from build_loader_graphics import DARK, PAINT, STEEL, TRIM

    # Painted weldment with a dark wear face and a fine polished edge
    # only at the two outward-facing lips, where the clamps wrap around.
    for lip, ((x, y, z), (width, height, depth)) in zip((-1, 1), RAIL_BOXES):
        plate(chassis, (x, y, z+.009), (width, height, depth-.009), .023, PAINT)
        plate(chassis, (x, y+lip*.029, z-.064), (width-.062, .024, .012), .007, DARK)
        plate(chassis, (x, y+lip*.046, z-.077), (width-.078, .005, .003), .003, STEEL)

    gusset = ((.36, .63), (.90, .64), (1.052, .75), (1.052, 1.16),
              (.86, 1.16), (.68, .99), (.43, .95))
    for sign in (-1, 1):
        outline = tuple((sign*x, y) for x, y in gusset)
        if sign < 0:
            outline = outline[::-1]
        chassis.profile((0, 0, -1.60), (0, 0, -1.766), outline, PAINT)
        x = sign * LEG_X
        plate(chassis, (x, .82, LEG_Z), HOUSING_HALF, .026, PAINT)
        plate(chassis, (x, 1.230, LEG_Z+.003), (.095, .063, .095), .023, PAINT)
        plate(chassis, (x, 1.291, LEG_Z+.009), (.087, .016, .086), .018, PAINT)
        plate(chassis, (x, .451, LEG_Z), (.102, .034, .103), .016, DARK)
        plate(chassis, (x, .455, LEG_Z-.101), (.076, .022, .007), .006, STEEL)
        plate(chassis, (x, .892, LEG_Z-.096), (.073, .218, .010), .015, PAINT)
        # Recessed covers, grease fitting and visible end stops.
        plate(chassis, (x, 1.139, LEG_Z-.101), (.057, .043, .011), .008, TRIM)
        for y in (1.113, 1.162):
            for dx in (-.039, .039):
                chassis.tube((x+dx, y, LEG_Z-.109), (x+dx, y, LEG_Z-.121),
                             .009, STEEL, sides=6)
        tower_lamp(chassis, x)
        for y in (.70, 1.08):
            plate(chassis, (sign*.897, y, -1.917), (.025, .033, .018), .008, DARK)


def rail_carriage(carriage):
    from build_loader_graphics import DARK, PAINT, STEEL, TRIM

    # Two jaws wrap around the track edges. Each has two clamp pots.
    for y, lip in ((.70, -1), (1.08, 1)):
        plate(carriage, (0, y, -1.963), (.266, .072, .049), .023, PAINT)
        plate(carriage, (0, y+lip*.066, -1.900), (.236, .018, .046), .012, DARK)
        plate(carriage, (0, y+lip*.048, -1.912), (.216, .008, .025), .005, TRIM)
        for x in (-.187, .187):
            carriage.tube((x, y, -2.006), (x, y, -2.037), .042, DARK)
            carriage.tube((x, y, -2.037), (x, y, -2.045), .029, STEEL)
            carriage.tube((x, y, -2.045), (x, y, -2.058), .014, TRIM, sides=6)

    cast_pivot_web(carriage)
    plate(carriage, (.265, .89, -1.929), (.044, .043, .075), .014, PAINT)

    # The line ferrules seat against a distributor on the fixed side
    # of the kingpost. A narrow housing clears the post as it swings.
    plate(carriage, (0, .894, -2.251), (.054, .115, .008), .008, DARK)
    for x in (-.034, .034):
        for y in (.814, .870, .924, .976):
            carriage.tube((x, y, -2.258), (x, y, -2.269), .016, STEEL, sides=8)
    carriage.tube((.084, 1.153, -2.252), (.084, 1.153, -2.261), .013, STEEL)

    # These are the sideshift clamp lines, separate from the source
    # kingpost pipes that feed the rear arm.
    plate(carriage, (-.212, .890, -2.035), (.036, .045, .023), .008, DARK)
    for sign in (-1, 1):
        plate(carriage, (sign*.302, .888, -2.082), (.028, .159, .027), .017, PAINT)
        plate(carriage, (sign*.342, .631, -2.122), (.021, .100, .020), .013, PAINT)
    carriage.tube((.224, .745, -2.026), (.224, 1.035, -2.026), .007, STEEL, sides=8)
    for y in (.745, 1.035):
        carriage.tube((.224, y, -2.026), (.187, y, -2.039), .008, TRIM, sides=8)
    hose = ((-.187, 1.041, -2.039), (-.225, 1.029, -2.074), (-.262, 1.015, -2.112),
            (-.288, .986, -2.129), (-.305, .937, -2.133), (-.308, .869, -2.132),
            (-.298, .813, -2.125), (-.275, .774, -2.110), (-.235, .744, -2.074),
            (-.187, .739, -2.039))
    for a, b in zip(hose, hose[1:]):
        carriage.tube(a, b, .009, TRIM, sides=12)


def sideshift_swing_mounts(carriage, post):
    from build_loader_graphics import DARK, PAINT, STEEL, add

    for _, _, _, base, end, _, _ in SIDESHIFT_SWING_RAMS:
        x, y, z = base
        carriage.box((x, .554, z-.035), (.053, .025, .049), PAINT)
        carriage.box((x, .618, z+.022), (.047, .068, .025), PAINT)
        for offset in (-.050, .050):
            at = add(base, (0, offset, 0))
            carriage.tube(add(at, (0, -.009, 0)), add(at, (0, .009, 0)), .047, PAINT)
            x, y, z = end
            post.box((x*.49, y+offset, z-.018), (.063, .011, .048), PAINT)
        for part, at in ((carriage, base), (post, end)):
            part.tube(add(at, (0, -.065, 0)), add(at, (0, .065, 0)), .020, STEEL)
            part.tube(add(at, (0, .058, 0)), add(at, (0, .066, 0)), .025, DARK, sides=8)


def stabilizer_foot(leg, x):
    from build_loader_graphics import DARK, PAINT, STEEL, TRIM

    # Keep the inner column seated inside the tower at full drop.
    leg.profile((x, .39, LEG_Z), (x, 1.15, LEG_Z),
                chamfered_outline(*LEG_HALF[::2], .012), DARK)
    plate(leg, (x, PAD_CENTER_Y-.018, LEG_Z), (.145, .027, .120), .024, DARK)
    plate(leg, (x, PAD_CENTER_Y+.012, LEG_Z), (.133, .024, .106), .025, PAINT)
    for side in (-1, 1):
        leg.beam((x+side*.086, .375, LEG_Z-.054), (x+side*.067, .431, LEG_Z+.025),
                 .020, .034, PAINT)
    # Give the bottom wear plate a visible edge and expose both ends
    # of the pin without moving the contact face or the leg pivot.
    for side in (-1, 1):
        leg.box((x+side*.126, PAD_CENTER_Y-.027, LEG_Z), (.017, .011, .098), TRIM)
        leg.tube((x+side*.078, .406, LEG_Z), (x+side*.107, .406, LEG_Z), .032, PAINT)
        leg.tube((x+side*.107, .406, LEG_Z), (x+side*.124, .406, LEG_Z), .021, STEEL)
        leg.tube((x+side*.124, .406, LEG_Z), (x+side*.132, .406, LEG_Z), .012, DARK, sides=8)


def build_rear_frame(vehicle, carriage):
    """Reparent the articulated assembly and add the variant's rear hardware."""
    from build_loader_graphics import DARK, PAINT, STEEL, Part, add

    by_name = {part.name: part for part in vehicle}
    chassis = by_name["body"]
    post = by_name["swing_post"]
    post.parent = carriage.name
    for side in "lr":
        by_name[f"swing_{side}_barrel"].parent = carriage.name

    # The swing mounts originate in the center-mount rest pose. All their
    # vertices are kept in the carriage frame when it is moved rearward.
    sideshift_swing_mounts(carriage, post)
    rear_parts = {carriage.name}
    for part in [carriage, *vehicle]:
        if part.name == carriage.name or part.parent in rear_parts:
            part.origin = add(part.origin, REAR_OFFSET)
            rear_parts.add(part.name)
    assert carriage.origin == CARRIAGE_ORIGIN

    rear_rail_frame(chassis)
    rail_carriage(carriage)
    for side, sign in (("l", 1), ("r", -1)):
        x = sign * LEG_X
        leg = by_name[f"stabilizer_{side}"]
        leg.origin = (x, LEG_ORIGIN_Y, LEG_Z)
        stabilizer_foot(leg, x)

    barrel = Part("shift_barrel", SHIFT_EYE, "body")
    rod = Part("shift_shaft", SHIFT_ROD_EYE, carriage.name)
    sleeve = Part("shift_sleeve", (0, 0, 0))
    for part, length, radius, material in (
        (barrel, SHIFT_LENGTH, .042, DARK),
        (rod, SHIFT_LENGTH, .020, STEEL),
    ):
        part.tube(part.origin, add(part.origin, (0, 0, length)), radius, material)
    barrel.tube(add(SHIFT_EYE, (0, 0, SHIFT_LENGTH-.043)),
                add(SHIFT_EYE, (0, 0, SHIFT_LENGTH)), .046, STEEL)
    barrel.tube(add(SHIFT_EYE, (0, .024, .102)), add(SHIFT_EYE, (0, .050, .102)),
                .015, STEEL, sides=6)
    for part in (barrel, rod):
        part.tube(add(part.origin, (0, -.038, 0)), add(part.origin, (0, .038, 0)),
                  .041, PAINT)
    sleeve.tube((0, 0, -SLEEVE_LENGTH / 2), (0, 0, SLEEVE_LENGTH / 2), .030, STEEL)
    for part, eye in ((chassis, SHIFT_EYE), (carriage, SHIFT_ROD_EYE)):
        part.tube(add(eye, (0, -.051, 0)), add(eye, (0, .051, 0)), .025, STEEL)

    vehicle.insert(1, carriage)
    vehicle.extend((barrel, rod, sleeve))
    return '[[pinned_ram]]\nbarrel = "shift_barrel"\nrod = "shift_shaft"\nsleeve = "shift_sleeve"\nacross = "y"'
