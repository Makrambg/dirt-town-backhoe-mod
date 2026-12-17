import struct, json, math, os, subprocess
from collections import Counter, OrderedDict

SCALE = 3.1
Y_OFF = 0.4712  # tyre bottom at y = 0

data = open("work/src/mint-backhoe-loader.glb", "rb").read()
c0_len, _ = struct.unpack_from("<I4s", data, 12)
gltf = json.loads(data[20:20+c0_len].decode("utf-8"))
c1_off = 20 + c0_len
c1_len, _ = struct.unpack_from("<I4s", data, c1_off)
bin_data = data[c1_off+8:c1_off+8+c1_len]

def read_accessor(idx):
    acc = gltf["accessors"][idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    fmt_c = {5120: "b", 5121: "B", 5122: "h", 5123: "H", 5125: "I", 5126: "f"}[acc["componentType"]]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    st = struct.Struct("<" + fmt_c * ncomp)
    step = bv.get("byteStride") or st.size
    return [st.unpack_from(bin_data, off + i * step)[0 if ncomp == 1 else slice(None)] for i in range(acc["count"])]

prim = gltf["meshes"][0]["primitives"][0]
raw_pos = read_accessor(prim["attributes"]["POSITION"])
raw_nrm = read_accessor(prim["attributes"]["NORMAL"])
uv  = read_accessor(prim["attributes"]["TEXCOORD_0"])
idx = read_accessor(prim["indices"])

# Load basecolor ppm
with open("work/src/basecolor_bin.ppm", "rb") as f:
    f.readline(); line = f.readline().strip()
    while line.startswith(b"#"): line = f.readline().strip()
    tw, th = map(int, line.split()); f.readline()
    rgb_bytes = f.read()

vcol = []
for u, v in uv:
    iu = int((u % 1.0) * (tw - 1))
    iv = int((v % 1.0) * (th - 1))
    o = (iv * tw + iu) * 3
    vcol.append((rgb_bytes[o], rgb_bytes[o+1], rgb_bytes[o+2]))

# Scaled positions in Dirt Town metres (x=left, y=up, z=forward, ground y=0)
pos = [(p[0]*SCALE, (p[1]+Y_OFF)*SCALE, p[2]*SCALE) for p in raw_pos]

# Exact wheel centers & tightened radii (in scaled metres)
FW_Z, FW_Y, FW_R = 0.371 * SCALE, (-0.290 + Y_OFF) * SCALE, 0.186 * SCALE
RW_Z, RW_Y, RW_R = -0.203 * SCALE, (-0.265 + Y_OFF) * SCALE, 0.214 * SCALE

def classify(cx, cy, cz):
    # 1. Wheels (cylindrical volumes outside chassis |x| > 0.50m)
    if abs(cx) > 0.50:
        if math.hypot(cz - FW_Z, cy - FW_Y) < FW_R:
            return "wheel_fl" if cx > 0 else "wheel_fr"
        if math.hypot(cz - RW_Z, cy - RW_Y) < RW_R:
            return "wheel_rl" if cx > 0 else "wheel_rr"
    # 2. Front bucket (z > 2.08m)
    if cz > 2.08:
        return "front_bucket"
    # 3. Front loader arms
    if cz > 1.05 and (cy > 1.12 or cz > 1.65 or abs(cx) > 0.42):
        return "loader_arm"
    # 4. Rear backhoe bucket
    if cz < -2.42 and cy < 1.38:
        return "backhoe_bucket"
    # 5. Rear backhoe stick
    if cz < -2.08 and (cy < 2.95) and (cz < -2.12 - 0.14 * (2.85 - cy)):
        return "backhoe_stick"
    # 6. Rear backhoe boom
    if cz < -1.52 and cy > 0.85 and abs(cx) < 0.35:
        return "backhoe_boom"
    # 7. Left & right vertical hydraulic stabilizer legs
    if -1.86 < cz < -1.54 and cy < 1.56 and abs(cx) > 0.35:
        return "stabilizer_l" if cx > 0 else "stabilizer_r"
    return "body"

tris = [(idx[i], idx[i+1], idx[i+2]) for i in range(0, len(idx), 3)]
by_part = OrderedDict((k, []) for k in [
    "body", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr",
    "loader_arm", "front_bucket", "backhoe_boom", "backhoe_stick", "backhoe_bucket",
    "stabilizer_l", "stabilizer_r"
])

for a, b, c in tris:
    pa, pb, pc = pos[a], pos[b], pos[c]
    cx = (pa[0]+pb[0]+pc[0])/3
    cy = (pa[1]+pb[1]+pc[1])/3
    cz = (pa[2]+pb[2]+pc[2])/3
    by_part[classify(cx, cy, cz)].append((a, b, c))

# Compute exact bounding boxes and pivots
part_stats = {}
for name, p_tris in by_part.items():
    pts = [pos[i] for t in p_tris for i in t]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    part_stats[name] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), len(p_tris))
    print(f"  {name:16s}: {len(p_tris):5d} tris | x={min(xs):+.2f}..{max(xs):+.2f} y={min(ys):+.2f}..{max(ys):+.2f} z={min(zs):+.2f}..{max(zs):+.2f}")

# Pivots in game coordinates (x=left, y=up, z=forward)
pivots = {
    "body":           (0.0, 0.0, 0.0),
    "wheel_fl":       ((part_stats["wheel_fl"][0]+part_stats["wheel_fl"][1])/2, FW_Y, FW_Z),
    "wheel_fr":       ((part_stats["wheel_fr"][0]+part_stats["wheel_fr"][1])/2, FW_Y, FW_Z),
    "wheel_rl":       ((part_stats["wheel_rl"][0]+part_stats["wheel_rl"][1])/2, RW_Y, RW_Z),
    "wheel_rr":       ((part_stats["wheel_rr"][0]+part_stats["wheel_rr"][1])/2, RW_Y, RW_Z),
    "loader_arm":     (0.0, 1.65, 1.08),
    "front_bucket":   (0.0, 0.58, 2.12),
    "backhoe_boom":   (0.0, 0.92, -1.58),
    "backhoe_stick":  (0.0, 2.86, -2.12),
    "backhoe_bucket": (0.0, 1.32, -2.55),
    "stabilizer_l":   ( 0.55, 1.15, -1.70),
    "stabilizer_r":   (-0.55, 1.15, -1.70),
}

# Render color-coded parts preview
PART_COLORS = {
    "body":           (220, 175, 45),
    "wheel_fl":       (45, 45, 55),
    "wheel_fr":       (65, 65, 75),
    "wheel_rl":       (35, 35, 45),
    "wheel_rr":       (55, 55, 65),
    "loader_arm":     (235, 110, 35),
    "front_bucket":   (210, 45, 45),
    "backhoe_boom":   (45, 155, 220),
    "backhoe_stick":  (65, 195, 95),
    "backhoe_bucket": (175, 65, 210),
    "stabilizer_l":   (20, 180, 175),
    "stabilizer_r":   (15, 150, 155),
}
W, H = 900, 500
buf = bytearray([240] * (W * H * 3))
zbuf = [-1e9] * (W * H)
def to_side(z, y):
    return 50.0 + (z + 3.1) / 6.2 * 800.0, 450.0 - (y + 0.2) / 3.5 * 400.0

for pt, p_tris in by_part.items():
    col = bytes(PART_COLORS[pt])
    for a, b, c in p_tris:
        pa, pb, pc = pos[a], pos[b], pos[c]
        depth = (pa[0] + pb[0] + pc[0]) / 3.0
        x0, y0 = to_side(pa[2], pa[1])
        x1, y1 = to_side(pb[2], pb[1])
        x2, y2 = to_side(pc[2], pc[1])
        minx = max(0, int(min(x0, x1, x2)))
        maxx = min(W - 1, int(max(x0, x1, x2)) + 1)
        miny = max(0, int(min(y0, y1, y2)))
        maxy = min(H - 1, int(max(y0, y1, y2)) + 1)
        den = (y1 - y2)*(x0 - x2) + (x2 - x1)*(y0 - y2)
        if abs(den) < 1e-6: continue
        for py in range(miny, maxy + 1):
            for px in range(minx, maxx + 1):
                w0 = ((y1 - y2)*(px - x2) + (x2 - x1)*(py - y2)) / den
                w1 = ((y2 - y0)*(px - x2) + (x0 - x2)*(py - y2)) / den
                w2 = 1.0 - w0 - w1
                if w0 >= 0 and w1 >= 0 and w2 >= 0:
                    pi = py * W + px
                    if depth > zbuf[pi]:
                        zbuf[pi] = depth
                        o = pi * 3
                        buf[o:o+3] = col

# Draw red crosshairs at moving pivots
for pname, (_, py_m, pz_m) in pivots.items():
    if pname == "body": continue
    sx, sy = map(int, to_side(pz_m, py_m))
    for d in range(-7, 8):
        for dx, dy in ((d, 0), (0, d)):
            px_, py_ = sx + dx, sy + dy
            if 0 <= px_ < W and 0 <= py_ < H:
                o = (py_ * W + px_) * 3
                buf[o:o+3] = b"\xff\xff\xff"

with open("work/parts_preview_v2.ppm", "wb") as f:
    f.write(f"P6\n{W} {H}\n255\n".encode() + buf)
subprocess.run(["magick", "work/parts_preview_v2.ppm", "work/parts_preview_v2.png"], check=True)

# Write OBJ + MTL with vertex colors for dt_mesh.py
os.makedirs("work/dist/source_obj", exist_ok=True)
obj_path = "work/dist/source_obj/backhoe_loader.obj"
mtl_path = "work/dist/source_obj/backhoe_loader.mtl"
with open(mtl_path, "w") as mf:
    mf.write("newmtl paint_mat10\nKd 0.85 0.65 0.15\n\n")
    mf.write("newmtl glass_cab\nKd 0.60 0.70 0.78\n\n")

with open(obj_path, "w") as of:
    of.write("# CC0 Backhoe Loader segmented for Dirt Town (scale 3.1x, ground y=0)\n")
    of.write("mtllib backhoe_loader.mtl\n")
    for p, c in zip(pos, vcol):
        of.write(f"v {p[0]:.5f} {p[1]:.5f} {p[2]:.5f} {c[0]/255:.4f} {c[1]/255:.4f} {c[2]/255:.4f}\n")
    for n in raw_nrm:
        of.write(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
    for pname, p_tris in by_part.items():
        of.write(f"o {pname}\nusemtl paint_mat10\n")
        for a, b, c in p_tris:
            of.write(f"f {a+1}//{a+1} {b+1}//{b+1} {c+1}//{c+1}\n")

print("Wrote OBJ:", obj_path)

# Build DIGM v2 .mesh with dt_mesh.py
os.makedirs("work/dist/cc0_backhoe_mod", exist_ok=True)
mesh_path = "work/dist/cc0_backhoe_mod/backhoe_loader.mesh"
cmd = ["python3", "work/tools/dt_mesh.py", "obj", obj_path, mesh_path]
for pname, (px_, py_, pz_) in pivots.items():
    cmd += ["--pivot", f"{pname}={px_:.4f},{py_:.4f},{pz_:.4f}"]
subprocess.run(cmd, check=True)
subprocess.run(["python3", "work/tools/dt_mesh.py", "info", mesh_path], check=True)

# Render 640x480 three-quarter thumbnail JPEG (cc0_backhoe.jpg)
TW, TH = 640, 480
tbuf = bytearray(TW * TH * 3)
# Nice studio gradient background
for y in range(TH):
    t = y / TH
    r = int(225 - 35 * t); g = int(232 - 32 * t); b = int(240 - 28 * t)
    row = bytes([r, g, b]) * TW
    tbuf[y*TW*3:(y+1)*TW*3] = row
tzbuf = [-1e9] * (TW * TH)

# Rotate camera around Y by 35 deg, pitch down 18 deg
yaw = math.radians(52)
pitch = math.radians(16)
cy_, sy_ = math.cos(yaw), math.sin(yaw)
cp_, sp_ = math.cos(pitch), math.sin(pitch)
light = (0.45, 0.80, 0.38)
ln = math.sqrt(sum(x*x for x in light))
light = tuple(x/ln for x in light)

def proj(p):
    # center model around (0, 1.35, 0.0)
    x, y, z = p[0], p[1] - 1.35, p[2]
    rx = x * cy_ + z * sy_
    rz = -x * sy_ + z * cy_
    ry = y * cp_ - rz * sp_
    rz2 = y * sp_ + rz * cp_
    # perspective
    dist = 8.8 - rz2
    f = 680.0 / dist
    return TW * 0.50 + rx * f, TH * 0.53 - ry * f, rz2

for a, b, c in tris:
    pa, pb, pc = pos[a], pos[b], pos[c]
    # face normal for subtle shading
    u = (pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2])
    v = (pc[0]-pa[0], pc[1]-pa[1], pc[2]-pa[2])
    fn = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    fl = math.sqrt(sum(q*q for q in fn))
    if fl < 1e-9: continue
    ndotl = max(0.0, (fn[0]*light[0] + fn[1]*light[1] + fn[2]*light[2]) / fl)
    shade = 0.55 + 0.45 * ndotl
    ca, cb, cc = vcol[a], vcol[b], vcol[c]
    col = bytes([
        min(255, int(((ca[0]+cb[0]+cc[0])/3) * shade)),
        min(255, int(((ca[1]+cb[1]+cc[1])/3) * shade)),
        min(255, int(((ca[2]+cb[2]+cc[2])/3) * shade)),
    ])
    x0, y0, z0 = proj(pa)
    x1, y1, z1 = proj(pb)
    x2, y2, z2 = proj(pc)
    depth = (z0 + z1 + z2) / 3.0
    minx = max(0, int(min(x0, x1, x2)))
    maxx = min(TW - 1, int(max(x0, x1, x2)) + 1)
    miny = max(0, int(min(y0, y1, y2)))
    maxy = min(TH - 1, int(max(y0, y1, y2)) + 1)
    den = (y1 - y2)*(x0 - x2) + (x2 - x1)*(y0 - y2)
    if abs(den) < 1e-5: continue
    for py in range(miny, maxy + 1):
        for px in range(minx, maxx + 1):
            w0 = ((y1 - y2)*(px - x2) + (x2 - x1)*(py - y2)) / den
            w1 = ((y2 - y0)*(px - x2) + (x0 - x2)*(py - y2)) / den
            w2 = 1.0 - w0 - w1
            if w0 >= 0 and w1 >= 0 and w2 >= 0:
                pi = py * TW + px
                if depth > tzbuf[pi]:
                    tzbuf[pi] = depth
                    o = pi * 3
                    tbuf[o:o+3] = col

with open("work/thumb.ppm", "wb") as f:
    f.write(f"P6\n{TW} {TH}\n255\n".encode() + tbuf)
subprocess.run(["magick", "work/thumb.ppm", "-quality", "90", "work/dist/cc0_backhoe_mod/cc0_backhoe.jpg"], check=True)
print("Rendered 640x480 thumbnail: work/dist/cc0_backhoe_mod/cc0_backhoe.jpg")
