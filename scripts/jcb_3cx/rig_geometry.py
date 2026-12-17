"""3CX pin centres in the GLB rest pose, in Dirt Town metres (left, up, forward)."""
from math import dist

PIVOTS = {
    'body': (0, 0, 0),
    'loader_arm': (0, 1.609, .436),        # through pins 190/203
    'bracket': (0, .204, 2.606),           # 191/195, lower shovel pin
    'swing_post': (0, .80, -1.998),        # vertical kingpin 542/543
    'backhoe_boom': (0, .548, -2.316),     # 138/201
    'backhoe_stick': (0, 2.821, -2.574),   # 142/147
    'backhoe_bucket': (0, 1.137, -3.213),  # 214/223
    'stabilizer_l': (.52, 1.20, -1.69),
    'stabilizer_r': (-.52, 1.20, -1.69),
}
PARENTS = {
    'loader_arm': 'body', 'bracket': 'loader_arm', 'swing_post': 'body',
    'backhoe_boom': 'swing_post', 'backhoe_stick': 'backhoe_boom',
    'backhoe_bucket': 'backhoe_stick', 'stabilizer_l': 'body', 'stabilizer_r': 'body',
}
# The two side plates of each linkage share one centre-plane solver.
# label, rocker parent, carrier, fixed pin, free pin, lug on carrier
BAR = (0, .493, 2.715)
LEVEL_PIN = (0, 1.405, 1.235)
LINKS = (
    ('level', 'loader_arm', 'body', LEVEL_PIN, (0, 1.093, 1.183), (0, 1.427, .520)),
    ('front', 'loader_arm', 'bracket', (0, .538, 2.206), (0, .913, 2.385), BAR),
    ('rear', 'backhoe_stick', 'backhoe_bucket', (0, 1.399, -3.150), (0, .982, -3.343), (0, .949, -2.961)),
)


def relative(point, origin):
    return [round(a-b, 6) for a,b in zip(point, origin)]


def add_linkages(parts, part_type):
    for label, parent, carrier, pivot, free, lug in LINKS:
        rocker, link = label+'_rocker', label+'_link'
        parts[rocker] = part_type(rocker, pivot, parent)
        parts[link] = part_type(link, free, rocker)
        yield (f'[[rocker_link]]\nrocker = "{rocker}"\nlink = "{link}"\ncarrier = "{carrier}"\n'
               f'lug = {relative(lug, PIVOTS[carrier])[1:]}\nlength = {dist(lug, free):.8f}')


# Hydraulic eyes are distinct from the hinges. Keep the barrels shorter than
# their minimum installed distances, including the empty bracket release stroke.
BOOM_BASE = (0, .88, -2.105)
CYLINDERS = (
    ('lift_l','body','loader_arm',(.46,1.041,.458),(.46,.897,1.443),.79,.047),
    ('lift_r','body','loader_arm',(-.46,1.041,.458),(-.46,.897,1.443),.79,.047),
    ('curl_l','level_rocker','front_rocker',(.46,1.797,1.191),(.46,.913,2.385),1.04,.046),
    ('curl_r','level_rocker','front_rocker',(-.46,1.797,1.191),(-.46,.913,2.385),1.04,.046),
    ('boom','swing_post','backhoe_boom',BOOM_BASE,(0,1.551,-1.927),.63,.061),
    ('dipper','backhoe_boom','backhoe_stick',(0,1.551,-1.927),(0,3.223,-2.457),.94,.049),
    ('rear_curl','backhoe_stick','rear_rocker',(0,2.777,-3.022),(0,1.155,-3.405),.93,.042),
)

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
    'backhoe_stick': {75,76,150,151,165,166,171,199,213,214,223,
                      297,298,300,301,305,307,309,310,346,387,511},
    'rear_rocker': {82,106,107,202,215},
    'rear_link': {90},
    'backhoe_bucket': {54,70,125,126,189,198},
    'stabilizer_l': {68,194,206},
    'stabilizer_r': {69,209,217},
    # Baked hoses and hydraulic parts crossing moving joints.
    None: {4,6,7,8,9,15,16,27,28,135,136,137,140,141,143,225,226,
           537,541,544,545,548,551,552,553,559},
}
COMPONENTS = {idx: name for name, ids in GROUPS.items() for idx in ids}
assert len(COMPONENTS) == sum(map(len, GROUPS.values()))
