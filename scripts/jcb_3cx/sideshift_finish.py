"""Color the sideshift mesh using the source model's vertex shading."""
from math import sin, hypot
from build_loader_graphics import BAKED, PAINT


def noise(x, y, z):
    # Stable, low amplitude variation in the mesh's local coordinates.
    return (sin(17*x+9*y+13*z)*sin(11*x-21*y+7*z) +
            .45*sin(63*x+47*y-38*z)) / 1.45


def finish_sideshift(parts):
    for part in parts:
        name = part.name
        paint = part.faces.pop(PAINT, [])
        baked = part.faces.pop(BAKED, [])
        # Generated painted metal uses the same palette as the source panels.
        generated = set(paint)
        faces = baked + paint
        for face in faces:
            is_paint = face in generated
            result = []
            for vertex in face:
                x,y,z,nx,ny,nz,r,g,b,a = vertex
                variation = noise(x,y,z)
                yellow = 1.20*g < r < 2.10*g and g > 1.35*b and r > 75
                if (r,g,b) in ((202,34,24),(235,138,30)):
                    rgb = (r,g,b)  # Keep the protected rear lenses red and amber.
                elif name == 'dipper_slide' and (is_paint or yellow):
                    # The moving tube and its welded mount are less glossy
                    # than the outside of the fixed, branded dipper.
                    shade = (0.95 if is_paint else min(1.06, max(.54, r/203)))
                    shade *= 1 + .020*variation
                    rgb = (198*shade, 133*shade, 25*shade)
                elif is_paint or yellow:
                    # Preserve lighting variation and original dark panel seams.
                    shade = 1.0 if is_paint else min(1.12, max(.54, r/224))
                    shade *= 1 + .035*variation
                    rgb = (246*shade, 168*shade, 19*shade)
                elif name.startswith('wheel_') and max(r,g,b) < 110:
                    radius = .525 if name.startswith('wheel_f') else .615
                    tread = max(0, min(1, (hypot(y,z)/radius - .925)/.068))
                    shade = .60 + .23*max(r,g,b)/90 + .23*tread + .065*variation
                    rgb = (48*shade, 50*shade, 49*shade)
                elif name == 'body' and 1.18 < y < 2.72 and max(r,g,b) < 126 and max(r,g,b)-min(r,g,b) < 21:
                    # Cab framing, window seals and fender trim.
                    shade = (.42 + .006*max(r,g,b))*(1+.035*variation)
                    rgb = (41*shade,44*shade,46*shade)
                elif name in ('backhoe_bucket','bucket_teeth'):
                    shade = min(1.55, max(.65, max(r,g,b)/100)) * (1+.075*variation)
                    # Scouring is strongest at the tooth tips and the cutting lip.
                    wear = max(0, min(1, (-y-.09)/.18 if name == 'bucket_teeth' else (z-.62)/.10))
                    polish = wear*(76+13*sin(120*x))
                    rgb = (68*shade+polish,65*shade+polish,58*shade+polish)
                elif name == 'sideshift_carriage' and max(r,g,b) < 115:
                    shade = .9 + .09*variation
                    rgb = (40*shade, 43*shade, 42*shade)
                else:
                    rgb = (r,g,b)
                result.append((x,y,z,nx,ny,nz,*(max(0,min(255,round(c))) for c in rgb),a))
            part.faces[BAKED].append(tuple(result))

    from sideshift_markings import add_sideshift_markings
    add_sideshift_markings(parts)
