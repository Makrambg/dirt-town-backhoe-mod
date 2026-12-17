import math, os, shutil, subprocess

OUT_DIR = "work/dist/attachments/cc0_backhoe_attachments"
SRC_DIR = "work/attachments_src"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(SRC_DIR, exist_ok=True)

class MeshBuilder:
    def __init__(self):
        self.verts = []   # (x, y, z, r, g, b)
        self.tris = []    # (i0, i1, i2)

    def add_box(self, x0, x1, y0, y1, z0, z1, col):
        r, g, b = col
        base = len(self.verts)
        corners = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        for x, y, z in corners:
            self.verts.append((x, y, z, r, g, b))
        faces = [
            (0, 2, 1), (0, 3, 2), # -Z
            (4, 5, 6), (4, 6, 7), # +Z
            (0, 1, 5), (0, 5, 4), # -Y
            (2, 3, 7), (2, 7, 6), # +Y
            (0, 4, 7), (0, 7, 3), # -X
            (1, 2, 6), (1, 6, 5), # +X
        ]
        for a, b_, c in faces:
            self.tris.append((base + a, base + b_, base + c))

    def add_tapered_fork(self, x0, x1, y_bot, y_top_back, y_top_tip, z_back, z_tip, col):
        r, g, b = col
        base = len(self.verts)
        corners = [
            (x0, y_bot, z_back), (x1, y_bot, z_back), (x1, y_top_back, z_back), (x0, y_top_back, z_back),
            (x0, y_bot, z_tip),  (x1, y_bot, z_tip),  (x1, y_top_tip, z_tip),   (x0, y_top_tip, z_tip),
        ]
        for x, y, z in corners:
            self.verts.append((x, y, z, r, g, b))
        faces = [
            (0, 2, 1), (0, 3, 2),
            (4, 5, 6), (4, 6, 7),
            (0, 1, 5), (0, 5, 4),
            (2, 3, 7), (2, 7, 6),
            (0, 4, 7), (0, 7, 3),
            (1, 2, 6), (1, 6, 5),
        ]
        for a, b_, c in faces:
            self.tris.append((base + a, base + b_, base + c))

    def add_cylinder_y(self, cx, cz, y0, y1, r0, r1, segs, col):
        cr, cg, cb = col
        base = len(self.verts)
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            self.verts.append((cx + r0 * ca, y0, cz + r0 * sa, cr, cg, cb))
            self.verts.append((cx + r1 * ca, y1, cz + r1 * sa, cr, cg, cb))
        c_bot = len(self.verts); self.verts.append((cx, y0, cz, cr, cg, cb))
        c_top = len(self.verts); self.verts.append((cx, y1, cz, cr, cg, cb))
        for i in range(segs):
            ni = (i + 1) % segs
            b0, t0 = base + 2 * i, base + 2 * i + 1
            b1, t1 = base + 2 * ni, base + 2 * ni + 1
            self.tris.append((b0, b1, t1))
            self.tris.append((b0, t1, t0))
            self.tris.append((c_bot, b1, b0))
            self.tris.append((c_top, t0, t1))

    def write_obj_and_mesh(self, name, obj_path, mesh_path):
        mtl_path = os.path.splitext(obj_path)[0] + ".mtl"
        with open(mtl_path, "w") as mf:
            mf.write("newmtl paint_mat10\nKd 0.5 0.5 0.5\n")
        with open(obj_path, "w") as of:
            of.write(f"# {name}\nmtllib {os.path.basename(mtl_path)}\n")
            for x, y, z, r, g, b in self.verts:
                of.write(f"v {x:.5f} {y:.5f} {z:.5f} {r/255:.4f} {g/255:.4f} {b/255:.4f}\n")
            of.write("o body\nusemtl paint_mat10\n")
            for a, b, c in self.tris:
                of.write(f"f {a+1} {b+1} {c+1}\n")
        subprocess.run([
            "python3", "work/tools/dt_mesh.py", "obj", obj_path, mesh_path,
            "--pivot", "body=0,0,0"
        ], check=True)

# 1) Heavy-Duty Pallet Forks (origin at rear quick-coupler hook)
DARK_STEEL = (48, 52, 58)
FORK_STEEL = (72, 78, 86)
SAFETY_YELLOW = (228, 174, 36)
CHROME = (185, 192, 198)

forks = MeshBuilder()
# Main carriage top & bottom horizontal beams (1.50m wide)
forks.add_box(-0.75, 0.75,  0.20, 0.34, 0.00, 0.12, DARK_STEEL)
forks.add_box(-0.75, 0.75, -0.34, -0.22, 0.00, 0.12, DARK_STEEL)
# Left/right vertical side plates + center coupler plate
forks.add_box(-0.75, -0.65, -0.34, 0.34, 0.00, 0.12, DARK_STEEL)
forks.add_box( 0.65,  0.75, -0.34, 0.34, 0.00, 0.12, DARK_STEEL)
forks.add_box(-0.26,  0.26, -0.22, 0.22, -0.04, 0.08, SAFETY_YELLOW)
# Quick-coupler hook ears on the back (-Z)
forks.add_box(-0.46, -0.36, -0.18, 0.26, -0.14, 0.00, DARK_STEEL)
forks.add_box( 0.36,  0.46, -0.18, 0.26, -0.14, 0.00, DARK_STEEL)
# Upper load backrest guard frame (protects cab)
forks.add_box(-0.72, -0.66, 0.34, 0.92, 0.02, 0.08, DARK_STEEL)
forks.add_box( 0.66,  0.72, 0.34, 0.92, 0.02, 0.08, DARK_STEEL)
forks.add_box(-0.72,  0.72, 0.86, 0.92, 0.02, 0.08, SAFETY_YELLOW)
for vx in (-0.40, -0.14, 0.14, 0.40):
    forks.add_box(vx - 0.02, vx + 0.02, 0.34, 0.86, 0.03, 0.07, DARK_STEEL)
# Twin forged steel forks (spaced at x = +-0.42m, 1.25m long forward +Z)
for fx in (-0.42, 0.42):
    # Vertical shank
    forks.add_box(fx - 0.065, fx + 0.065, -0.38, 0.36, 0.12, 0.19, FORK_STEEL)
    # Tapered horizontal tine
    forks.add_tapered_fork(fx - 0.065, fx + 0.065, -0.38, -0.31, -0.355, 0.12, 1.38, FORK_STEEL)
    # High-vis yellow tip stripe
    forks.add_tapered_fork(fx - 0.066, fx + 0.066, -0.381, -0.352, -0.356, 1.26, 1.38, SAFETY_YELLOW)

forks.write_obj_and_mesh(
    "pallet_forks_att",
    f"{SRC_DIR}/pallet_forks_att.obj",
    f"{OUT_DIR}/pallet_forks_att.mesh"
)

# 2) Hydraulic Rock Breaker / Jackhammer (origin at top quick-coupler bracket, chisel points down -Y)
breaker = MeshBuilder()
# Top quick-coupler mounting bracket ears
breaker.add_box(-0.24,  0.24, -0.06, 0.04, -0.22, 0.22, DARK_STEEL)
breaker.add_box(-0.22, -0.16,  0.04, 0.28, -0.18, 0.18, DARK_STEEL)
breaker.add_box( 0.16,  0.22,  0.04, 0.28, -0.18, 0.18, DARK_STEEL)
# Coupler pin bosses
breaker.add_box(-0.25,  0.25,  0.16, 0.23, -0.14, -0.07, CHROME)
breaker.add_box(-0.25,  0.25,  0.16, 0.23,  0.07,  0.14, CHROME)
# Main silenced breaker housing (yellow box body)
breaker.add_box(-0.22, 0.22, -1.06, -0.06, -0.22, 0.22, SAFETY_YELLOW)
# Heavy charcoal wear plates (front, back, lower collar)
breaker.add_box(-0.23, 0.23, -1.08, -0.86, -0.23, 0.23, DARK_STEEL)
breaker.add_box(-0.18, 0.18, -0.80, -0.18,  0.22, 0.25, DARK_STEEL)
breaker.add_box(-0.18, 0.18, -0.80, -0.18, -0.25, -0.22, DARK_STEEL)
# Hydraulic hose manifold ports on side
breaker.add_box(0.22, 0.29, -0.34, -0.20, -0.10, 0.10, DARK_STEEL)
# Lower tool bushing cylinder
breaker.add_cylinder_y(0.0, 0.0, -1.24, -1.06, 0.13, 0.15, 16, DARK_STEEL)
# Hardened steel moil-point chisel bit (tapers to sharp point at y = -1.85m)
breaker.add_cylinder_y(0.0, 0.0, -1.66, -1.24, 0.062, 0.065, 16, CHROME)
breaker.add_cylinder_y(0.0, 0.0, -1.86, -1.66, 0.008, 0.062, 16, CHROME)

breaker.write_obj_and_mesh(
    "hydraulic_breaker_att",
    f"{SRC_DIR}/hydraulic_breaker_att.obj",
    f"{OUT_DIR}/hydraulic_breaker_att.mesh"
)

# Copy the two detached bucket meshes from build_mod.py
shutil.copyfile(f"{SRC_DIR}/backhoe_bucket_att.mesh", f"{OUT_DIR}/backhoe_bucket_att.mesh")
shutil.copyfile(f"{SRC_DIR}/front_bucket_att.mesh", f"{OUT_DIR}/front_bucket_att.mesh")

# Simple OBJ thumbnail renderer (640x480 JPEG)
def render_obj_thumb(obj_path, out_jpg, yaw_deg=42, pitch_deg=18):
    verts, cols, tris = [], [], []
    for line in open(obj_path):
        w = line.split()
        if not w: continue
        if w[0] == "v":
            verts.append((float(w[1]), float(w[2]), float(w[3])))
            if len(w) >= 7:
                cols.append((int(float(w[4])*255), int(float(w[5])*255), int(float(w[6])*255)))
            else:
                cols.append((180, 180, 180))
        elif w[0] == "f":
            c = [int(t.split("/")[0]) - 1 for t in w[1:]]
            for j in range(1, len(c) - 1):
                tris.append((c[0], c[j], c[j+1]))
    # Auto-fit camera to mesh bounding box
    used = {i for t in tris for i in t}
    pts = [verts[i] for i in used]
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    cz = (min(p[2] for p in pts) + max(p[2] for p in pts)) / 2
    rad = max(math.sqrt((p[0]-cx)**2 + (p[1]-cy)**2 + (p[2]-cz)**2) for p in pts)
    TW, TH = 640, 480
    tbuf = bytearray(TW * TH * 3)
    for y in range(TH):
        t = y / TH
        tbuf[y*TW*3:(y+1)*TW*3] = bytes([int(225-35*t), int(232-32*t), int(240-28*t)]) * TW
    tzbuf = [-1e9] * (TW * TH)
    yaw = math.radians(yaw_deg); pitch = math.radians(pitch_deg)
    cy_, sy_ = math.cos(yaw), math.sin(yaw)
    cp_, sp_ = math.cos(pitch), math.sin(pitch)
    light = (0.45, 0.80, 0.38)
    ln = math.sqrt(sum(x*x for x in light))
    light = tuple(x/ln for x in light)
    cam_dist = max(2.2, rad * 3.1)
    def proj(p):
        x, y, z = p[0]-cx, p[1]-cy, p[2]-cz
        rx = x * cy_ + z * sy_
        rz = -x * sy_ + z * cy_
        ry = y * cp_ - rz * sp_
        rz2 = y * sp_ + rz * cp_
        f = 580.0 / (cam_dist - rz2)
        return TW * 0.50 + rx * f, TH * 0.52 - ry * f, rz2
    for a, b, c in tris:
        pa, pb, pc = verts[a], verts[b], verts[c]
        u = (pb[0]-pa[0], pb[1]-pa[1], pb[2]-pa[2])
        v = (pc[0]-pa[0], pc[1]-pa[1], pc[2]-pa[2])
        fn = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
        fl = math.sqrt(sum(q*q for q in fn))
        if fl < 1e-9: continue
        ndotl = abs((fn[0]*light[0] + fn[1]*light[1] + fn[2]*light[2]) / fl)
        shade = 0.50 + 0.50 * ndotl
        ca, cb, cc = cols[a], cols[b], cols[c]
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

render_obj_thumb(f"{SRC_DIR}/backhoe_bucket_att.obj", f"{OUT_DIR}/backhoe_dig_bucket.jpg", 40, 18)
render_obj_thumb(f"{SRC_DIR}/front_bucket_att.obj", f"{OUT_DIR}/loader_front_bucket.jpg", 48, 18)
render_obj_thumb(f"{SRC_DIR}/pallet_forks_att.obj", f"{OUT_DIR}/pallet_forks_att.jpg", 48, 22)
render_obj_thumb(f"{SRC_DIR}/hydraulic_breaker_att.obj", f"{OUT_DIR}/hydraulic_breaker_att.jpg", 35, 16)
print("Built all 4 attachment meshes and thumbnails.")
