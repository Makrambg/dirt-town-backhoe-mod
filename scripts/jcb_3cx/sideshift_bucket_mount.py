"""Visual Extradig slide and bucket-ram clevis around the existing rear curl pin."""

from build_loader_graphics import BAKED, DARK, STEEL, add, scale, sub
from rig_geometry import REAR_BASE
from sideshift_kingpost import side_plate

SOURCE_SADDLE = frozenset((76, 150, 151, 387, 511))
SOURCE_SLIDE_BEAM = 346
EYE_NECK_LENGTH = .063


def slide_color(source, normal):
    """Muted used paint on the box section, with a darker lower wear face."""
    if normal[2] > .72:
        # The underside stays ochre, but loses the pale source highlight.
        shade = 0.77 + 0.20*min(1.0, max(source)/190)
        return tuple(round(c*shade) for c in (169, 122, 33))
    # Replace the washed-out source highlights on the moving box only.
    shade = .79 + .18*min(1.0, max(source)/210)
    return tuple(round(c*shade) for c in (218, 147, 32))


def add_slide_tracks(slide):
    """Thin oiled contact faces in the same envelope as the bright old rails."""
    for side in (-1, 1):
        a = (side*.065, 1.23, -3.216)
        b = (side*.065, 2.68, -2.893)
        d = sub(b, a)
        # Work in the beam's local axes; subtle longitudinal streaking rather
        # than a bright stripe all the way along the running surface.
        slide.beam(add(a, (0, 0, -.028)), add(b, (0, 0, -.028)),
                   .006, .019, BAKED, (61, 58, 49, 255))
        start = add(a, scale(d, .07))
        end = add(a, scale(d, .97))
        slide.beam(add(start, (side*.004, 0, -.035)),
                   add(end, (side*.004, 0, -.035)),
                   .0025, .006, BAKED, (82, 75, 62, 255))


def add_bucket_mount(slide):
    """Blend the two low mounting cheeks into the telescoping box section."""
    _, y0, z0 = REAR_BASE

    def at(x, y=0, z=0):
        return add(REAR_BASE, (x, y, z))

    # Broad root parallel to the sliding beam, a rounded shoulder over the
    # hinge, and a short underside relief for the cylinder's swing arc.
    outline = (
        (-.092, -.162), (-.079, -.151), (.028, -.015), (.032, .003),
        (.029, .020), (.017, .035), (-.094, .087), (-.121, .095),
    )
    outline = tuple((u-z0, v+y0) for u, v in outline)
    for sign in (-1, 1):
        left, right = sorted((sign*.036, sign*.059))
        side_plate(slide, left, right, outline)
        # A low foot continues into the outside face, like a welded
        # reinforcement, while leaving the pin and inner guide profile alone.
        foot = ((-.111, -.175), (-.080, -.155), (-.059, -.063), (-.068, .010),
                (-.107, .116), (-.128, .123))
        plate_left, plate_right = sorted((sign*.053, sign*.066))
        side_plate(slide, plate_left, plate_right,
                   tuple((u-z0, v+y0) for u, v in foot))
        slide.tube(at(sign*.057), at(sign*.065), .032, BAKED, (173, 115, 25, 255), sides=24)
        slide.tube(at(sign*.065), at(sign*.069), .024, DARK, sides=24)
        slide.tube(at(sign*.069), at(sign*.071), .017, STEEL, sides=24)

    # A flush dark retaining collar and one small keeper screw rather than
    # the long surface strap of the previous model.
    slide.tube(at(-.071), at(.071), .014, STEEL, sides=20)
    slide.tube(at(-.067, .035, .012), at(-.072, .035, .012), .007, DARK, sides=8)


def add_barrel_eye(barrel, casing_color):
    """Dark pivot eye and painted casing shoulder in the moving ram frame."""
    base = barrel.origin
    barrel.tube(add(base, (-.034, 0, 0)), add(base, (.034, 0, 0)),
                .029, DARK, sides=24)
    shoulder = add(base, (0, 0, EYE_NECK_LENGTH))
    start_taper = add(base, (0, 0, .037))
    barrel.tube(base, start_taper, .027, BAKED, casing_color, sides=24)
    barrel.tube(start_taper, shoulder, .027, BAKED, casing_color, sides=24, tip_radius=.042)
