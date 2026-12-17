import struct, json, math, os, subprocess
from collections import OrderedDict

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

pos = [(p[0]*SCALE, (p[1]+Y_OFF)*SCALE, p[2]*SCALE) for p in raw_pos]

FW_Z, FW_Y, FW_R = 0.371 * SCALE, (-0.290 + Y_OFF) * SCALE, 0.186 * SCALE
RW_Z, RW_Y, RW_R = -0.203 * SCALE, (-0.265 + Y_OFF) * SCALE, 0.214 * SCALE

def classify(cx, cy, cz):
    if abs(cx) > 0.50:
        if math.hypot(cz - FW_Z, cy - FW_Y) < FW_R:
            return "wheel_fl" if cx > 0 else "wheel_fr"
        if math.hypot(cz - RW_Z, cy - RW_Y) < RW_R:
            return "wheel_rl" if cx > 0 else "wheel_rr"
    # 4-in-1 clamshell split: rear dozer blade vs front opening jaw
    if cz > 2.38:
        return "front_jaw"
    if cz > 2.08:
        return "front_blade"
    if cz > 1.05 and (cy > 1.12 or cz > 1.65 or abs(cx) > 0.42):
        return "loader_arm"
    if cz < -2.42 and cy < 1.38:
        return "backhoe_bucket"
    if cz < -2.08 and (cy < 2.95) and (cz < -2.12 - 0.14 * (2.85 - cy)):
        return "backhoe_stick"
    if cz < -1.52 and cy > 0.85 and abs(cx) < 0.35:
        return "backhoe_boom"
    if -1.86 < cz < -1.54 and cy < 1.56 and abs(cx) > 0.35:
        return "stabilizer_l" if cx > 0 else "stabilizer_r"
    return "body"

all_parts = [
    "body", "wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr",
    "loader_arm", "front_blade", "front_jaw",
    "backhoe_boom", "backhoe_stick", "backhoe_bucket",
    "stabilizer_l", "stabilizer_r"
]
by_part = OrderedDict((k, []) for k in all_parts)
tris = [(idx[i], idx[i+1], idx[i+2]) for i in range(0, len(idx), 3)]
for a, b, c in tris:
    pa, pb, pc = pos[a], pos[b], pos[c]
    cx = (pa[0]+pb[0]+pc[0])/3
    cy = (pa[1]+pb[1]+pc[1])/3
    cz = (pa[2]+pb[2]+pc[2])/3
    by_part[classify(cx, cy, cz)].append((a, b, c))

part_stats = {}
for name, p_tris in by_part.items():
    pts = [pos[i] for t in p_tris for i in t]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
    part_stats[name] = (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), len(p_tris))
    print(f"  {name:16s}: {len(p_tris):5d} tris | x={min(xs):+.2f}..{max(xs):+.2f} y={min(ys):+.2f}..{max(ys):+.2f} z={min(zs):+.2f}..{max(zs):+.2f}")

pivots = {
    "body":           (0.0, 0.0, 0.0),
    "wheel_fl":       ((part_stats["wheel_fl"][0]+part_stats["wheel_fl"][1])/2, FW_Y, FW_Z),
    "wheel_fr":       ((part_stats["wheel_fr"][0]+part_stats["wheel_fr"][1])/2, FW_Y, FW_Z),
    "wheel_rl":       ((part_stats["wheel_rl"][0]+part_stats["wheel_rl"][1])/2, RW_Y, RW_Z),
    "wheel_rr":       ((part_stats["wheel_rr"][0]+part_stats["wheel_rr"][1])/2, RW_Y, RW_Z),
    "loader_arm":     (0.0, 1.65, 1.08),
    "front_blade":    (0.0, 0.58, 2.12),
    "front_jaw":      (0.0, 0.78, 2.38),
    "backhoe_boom":   (0.0, 0.92, -1.58),
    "backhoe_stick":  (0.0, 2.86, -2.12),
    "backhoe_bucket": (0.0, 1.32, -2.55),
    "stabilizer_l":   ( 0.55, 1.15, -1.70),
    "stabilizer_r":   (-0.55, 1.15, -1.70),
}

def write_obj_and_mesh(part_names, obj_path, mesh_path, offset=(0.0, 0.0, 0.0), rename_map=None):
    os.makedirs(os.path.dirname(obj_path), exist_ok=True)
    os.makedirs(os.path.dirname(mesh_path), exist_ok=True)
    mtl_path = os.path.splitext(obj_path)[0] + ".mtl"
    mtl_name = os.path.basename(mtl_path)
    with open(mtl_path, "w") as mf:
        mf.write("newmtl paint_mat10\nKd 0.85 0.65 0.15\n\n")
    ox, oy, oz = offset
    with open(obj_path, "w") as of:
        of.write(f"# CC0 Backhoe Loader part export\nmtllib {mtl_name}\n")
        for p, c in zip(pos, vcol):
            of.write(f"v {p[0]-ox:.5f} {p[1]-oy:.5f} {p[2]-oz:.5f} {c[0]/255:.4f} {c[1]/255:.4f} {c[2]/255:.4f}\n")
        for n in raw_nrm:
            of.write(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}\n")
        for pname in part_names:
            out_name = (rename_map or {}).get(pname, pname)
            of.write(f"o {out_name}\nusemtl paint_mat10\n")
            for a, b, c in by_part[pname]:
                of.write(f"f {a+1}//{a+1} {b+1}//{b+1} {c+1}//{c+1}\n")
    cmd = ["python3", "work/tools/dt_mesh.py", "obj", obj_path, mesh_path]
    for pname in part_names:
        out_name = (rename_map or {}).get(pname, pname)
        px_, py_, pz_ = pivots[pname]
        cmd += ["--pivot", f"{out_name}={px_-ox:.4f},{py_-oy:.4f},{pz_-oz:.4f}"]
    subprocess.run(cmd, check=True)

# 1) Full segmented source OBJ (all 13 parts)
os.makedirs("work/dist/source_obj", exist_ok=True)
write_obj_and_mesh(
    all_parts,
    "work/dist/source_obj/backhoe_loader.obj",
    "work/tmp_full.mesh"
)

# 2) Carrier 1: cc0_backhoe (4-in-1 clamshell front shovel + rear quick-coupler, so rear bucket is detachable)
carrier1_parts = [p for p in all_parts if p != "backhoe_bucket"]
write_obj_and_mesh(
    carrier1_parts,
    "work/tmp_carrier1.obj",
    "work/dist/cc0_backhoe_mod/backhoe_loader.mesh"
)

# 3) Carrier 2: cc0_backhoe_qc (front quick-coupler for forks/buckets + full rear backhoe)
carrier2_parts = [p for p in all_parts if p not in ("front_blade", "front_jaw")]
write_obj_and_mesh(
    carrier2_parts,
    "work/tmp_carrier2.obj",
    "work/dist/cc0_backhoe_mod/backhoe_loader_qc.mesh"
)

# 4) Detached bucket attachments (centered at their coupler hook origin)
write_obj_and_mesh(
    ["backhoe_bucket"],
    "work/attachments_src/backhoe_bucket_att.obj",
    "work/attachments_src/backhoe_bucket_att.mesh",
    offset=pivots["backhoe_bucket"],
    rename_map={"backhoe_bucket": "body"}
)
write_obj_and_mesh(
    ["front_blade", "front_jaw"],
    "work/attachments_src/front_bucket_att.obj",
    "work/attachments_src/front_bucket_att.mesh",
    offset=pivots["front_blade"],
    rename_map={"front_blade": "body", "front_jaw": "body"}
)

# Render 640x480 thumbnails for both variants
def render_thumb(part_names, out_jpg, yaw_deg=52, pitch_deg=16):
    TW, TH = 640, 480
    tbuf = bytearray(TW * TH * 3)
    for y in range(TH):
        t = y / TH
        r = int(225 - 35 * t); g = int(232 - 32 * t); b = int(240 - 28 * t)
        tbuf[y*TW*3:(y+1)*TW*3] = bytes([r, g, b]) * TW
    tzbuf = [-1e9] * (TW * TH)
    yaw = math.radians(yaw_deg); pitch = math.radians(pitch_deg)
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    cp_, sp_ = math.cos(pitch), math.sin(pitch)
    light = (0.45, 0.80, 0.38)
    ln = math.sqrt(sum(x*x for x in light))
    light = tuple(x/ln for x in light)
    def proj(p):
        x, y, z = p[0], p[1] - 1.35, p[2]
        rx = x * cy_ + z * sy_
        rz = -x * sy_ + z * cy_
        ry = y * cp_ - rz * sp_
        rz2 = y * sp_ + rz * cp_
        f = 680.0 / (8.8 - rz2)
        return TW * 0.50 + rx * f, TH * 0.53 - ry * f, rz2
    for pname in part_names:
        for a, b, c in by_part[pname]:
            pa, pb, pc = pos[a], pos[b], pos[c]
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
            x0, y0, z0 = proj(pa); x1, y1, z1 = proj(pb); x2, y2, z2 = proj(pc)
            depth = (z0 + z1 + z2) / 3.0
            minx = max(0, int(min(x0, x1, x2))); maxx = min(TW - 1, int(max(x0, x1, x2)) + 1)
            miny = max(0, int(min(y0, y1, y2))); maxy = min(TH - 1, int(max(y0, y1, y2)) + 1)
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
    ppm = out_jpg + ".ppm"
    with open(ppm, "wb") as f:
        f.write(f"P6\n{TW} {TH}\n255\n".encode() + tbuf)
    subprocess.run(["magick", ppm, "-quality", "90", out_jpg], check=True)
    os.remove(ppm)

render_thumb(carrier1_parts, "work/dist/cc0_backhoe_mod/cc0_backhoe.jpg", yaw_deg=52, pitch_deg=16)
render_thumb(carrier2_parts, "work/dist/cc0_backhoe_mod/cc0_backhoe_qc.jpg", yaw_deg=45, pitch_deg=16)
print("Built v3 carrier meshes, detached bucket meshes, and thumbnails.")
