"""Visual Extradig bucket-ram clevis, sharing the existing rear curl pin."""

from build_loader_graphics import DARK, PAINT, STEEL, add
from rig_geometry import REAR_BASE

# Swap the source GLB saddle and its pin keepers only on the side-shift model.
SOURCE_SADDLE = frozenset((76, 150, 151, 387, 511))
EYE_NECK_LENGTH = .080


def add_bucket_mount(slide):
    """Weld two tapered ears to the sliding beam in the GLB rest frame."""
    def at(x, y=0, z=0):
        return add(REAR_BASE, (x, y, z))

    # Extrusion across +X: (section u, v) corresponds to (-Z, +Y).
    # Flat roots bury into the beam; the rounded noses surround the pin.
    ear = (
        (-.111, -.060), (-.069, -.054), (-.013, -.035), (.018, -.032),
        (.032, -.019), (.037, 0), (.031, .021), (.015, .034),
        (-.013, .039), (-.111, .067),
    )
    for sign in (-1, 1):
        inside, outside = sorted((sign*.036, sign*.057))
        slide.profile(at(inside), at(outside), ear, PAINT)
        slide.tube(at(sign*.057), at(sign*.064), .030, PAINT, sides=20)
        slide.tube(at(sign*.064), at(sign*.069), .024, STEEL, sides=20)

    # Recessed pin ends with one anti-rotation keeper and its fastener.
    slide.tube(at(-.071), at(.071), .017, STEEL, sides=16)
    slide.beam(at(-.071), at(-.071, .039, .026), .004, .011, DARK)
    slide.tube(at(-.075, .039, .026), at(-.079, .039, .026), .008, STEEL, sides=6)


def add_barrel_eye(barrel):
    """Fill the gap between the ears with an eye that rotates with the ram."""
    base = barrel.origin
    barrel.tube(add(base, (-.034, 0, 0)), add(base, (.034, 0, 0)),
                .029, DARK, sides=20)
    shoulder = add(base, (0, 0, EYE_NECK_LENGTH))
    barrel.tube(base, add(base, (0, 0, EYE_NECK_LENGTH-.012)), .030, DARK)
    barrel.tube(add(base, (0, 0, EYE_NECK_LENGTH-.012)), shoulder, .030, DARK,
                tip_radius=.042)
