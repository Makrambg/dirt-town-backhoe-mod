"""3CX pin centres in the GLB rest pose, in Dirt Town metres (left, up, forward)."""
from math import cos, dist, radians, sin

# The source GLB has the bucket tucked right up against the dipper.
# Move the neutral position so the 185 degree power arc fits inside
# the game's signed hinge angles without passing through +/-180.
BUCKET_ZERO = 20
BUCKET_LIMITS = (10 - BUCKET_ZERO, 195 - BUCKET_ZERO)
BUCKET_PIN = (0, 1.137, -3.213)
EXTENSION = 1.15
SLIDE_AXIS = (0, -cos(radians(12.55)), -sin(radians(12.55)))


def bucket_frame(point, origin=BUCKET_PIN):
    x,y,z = point
    _,py,pz = origin
    c,s = cos(radians(BUCKET_ZERO)),sin(radians(BUCKET_ZERO))
    return x, py+c*(y-py)-s*(z-pz), pz+s*(y-py)+c*(z-pz)

PIVOTS = {
    'body': (0, 0, 0),
    'loader_arm': (0, 1.609, .436),        # through pins 190/203
    'bracket': (0, .204, 2.606),           # 191/195, lower shovel pin
    'swing_post': (0, .80, -1.998),        # vertical kingpin 542/543
    'backhoe_boom': (0, .548, -2.316),     # 138/201
    'backhoe_stick': (0, 2.821, -2.574),   # 142/147
    'dipper_slide': (0, 1.46, -3.165),     # guide mouth on the fixed dipper
    'backhoe_bucket': BUCKET_PIN,          # 214/223
    'bucket_teeth': bucket_frame((0, 1.715, -2.72)),
    'stabilizer_l': (.52, 1.20, -1.69),
    'stabilizer_r': (-.52, 1.20, -1.69),
}
PARENTS = {
    'loader_arm': 'body', 'bracket': 'loader_arm', 'swing_post': 'body',
    'backhoe_boom': 'swing_post', 'backhoe_stick': 'backhoe_boom',
    'dipper_slide': 'backhoe_stick', 'backhoe_bucket': 'dipper_slide',
    'bucket_teeth': 'backhoe_bucket',
    'stabilizer_l': 'body', 'stabilizer_r': 'body',
}
# The two side plates of each linkage share one centre-plane solver.
# label, rocker parent, carrier, fixed pin, free pin, lug on carrier
BAR = (0, .493, 2.715)
LEVEL_PIN = (0, 1.405, 1.235)
LINKS = (
    ('level', 'loader_arm', 'body', LEVEL_PIN, (0, 1.093, 1.183), (0, 1.427, .520)),
    ('front', 'loader_arm', 'bracket', (0, .538, 2.206), (0, .913, 2.385), BAR),
    ('rear', 'dipper_slide', 'backhoe_bucket', (0, 1.399, -3.150), (0, .982, -3.343), (0, .949, -2.961)),
)


def relative(point, origin):
    return [round(a-b, 6) for a,b in zip(point, origin)]


def add_linkages(parts, part_type):
    for label, parent, carrier, pivot, free, lug in LINKS:
        rocker, link = label+'_rocker', label+'_link'
        parts[rocker] = part_type(rocker, pivot, parent)
        parts[link] = part_type(link, free, rocker)
        if label == 'rear':
            # A script-driven part takes its turn axis from a named child
            # marker. Both cross-pins must stay parallel to the bucket pin.
            for name, pos in ((rocker,pivot),(link,free)):
                axis = name+'_axis'
                parts[axis] = part_type(axis, (pos[0]+1,*pos[1:]), name)
            continue
        yield (f'[[rocker_link]]\nrocker = "{rocker}"\nlink = "{link}"\ncarrier = "{carrier}"\n'
               f'lug = {relative(lug, PIVOTS[carrier])[1:]}\nlength = {dist(lug, free):.8f}')


# Hydraulic eyes are distinct from the hinges. Keep the barrels shorter than
# their minimum installed distances, including the empty bracket release stroke.
BOOM_BASE = (0, .88, -2.105)
BOOM_EYE = (0, 2.035, -2.302)
# GLB web stations (height and depth in mm) and recessed depth in metres.
# Keep both side plates and the separate dipper pin above this channel.
BOOM_WEB = {
    (1011, -2188): -2.245, (1272, -2080): -2.315,
    (1500, -1980): -2.365, (1516, -1973): -2.368,
    (1528, -1976): -2.37, (1740, -2015): -2.405,
    (1758, -2019): -2.408, (1878, -2041): -2.425,
}
SWING_RAMS = tuple(
    ('swing_'+name,'body','swing_post',(side*.26,.383,-1.438),
     (side*.116,.383,-2.052),.435,.034)
    for name,side in (('l',1),('r',-1))
)
# Cross pin 61 mm off the sliding beam, leaving about 19 mm under the barrel.
REAR_BASE = (0,2.47,-3.091)
CYLINDERS = (
    ('lift_l','body','loader_arm',(.46,1.041,.458),(.46,.897,1.443),.79,.047),
    ('lift_r','body','loader_arm',(-.46,1.041,.458),(-.46,.897,1.443),.79,.047),
    ('curl_l','level_rocker','front_rocker',(.46,1.797,1.191),(.46,.913,2.385),1.04,.046),
    ('curl_r','level_rocker','front_rocker',(-.46,1.797,1.191),(-.46,.913,2.385),1.04,.046),
    ('boom','swing_post','backhoe_boom',BOOM_BASE,BOOM_EYE,1.06,.055),
    ('dipper','backhoe_boom','backhoe_stick',(0,1.551,-1.927),(0,3.223,-2.457),.94,.049),
    ('rear_curl','dipper_slide','rear_rocker',REAR_BASE,(0,1.155,-3.405),.69,.042),
) + SWING_RAMS

# Component numbers are stable only for the SHA-256 checked by build_3cx.
# Unlisted non-wheel parts (notably bonnet 72, towers 350/351 and 315/320)
# stay on the chassis. 127 and 128 are the actual solid loader side arms.
GROUPS = {
    'loader_arm': {79,84,112,113,116,117,127,128,188,192,207,221,245,246,573},
    'level_rocker': {83,86,176,177,179,180,218,219,302,303},
    'level_link': {193,216,229,230},
    'front_rocker': {80,88,249,255,260,272},
    'front_link': {265,268,269,271},
    'bracket': {191,195,200,205,208,210,220,222},
    'swing_post': {91,138,201,342,343},
    'backhoe_boom': {37,74,142,147,149,153,337,340,405,434,438,460,520,528,635,653},
    'backhoe_stick': {75,165,166,171,297,298,300,301,305,307,309,310},
    'dipper_slide': {76,150,151,199,213,214,223,346,387,511},
    'rear_rocker': {82,106,107,202,215},
    'rear_link': {90},
    'backhoe_bucket': {70,125,126,189,198},
    'bucket_teeth': {54},
    'stabilizer_l': {68,194,206},
    'stabilizer_r': {69,209,217},
    # Baked hoses and hydraulic parts crossing moving joints.
    None: {4,6,7,8,9,15,16,27,28,135,136,137,140,141,143,225,226,
           537,541,544,545,548,551,552,553,559},
}
COMPONENTS = {idx: name for name, ids in GROUPS.items() for idx in ids}
assert len(COMPONENTS) == sum(map(len, GROUPS.values()))
